// JSON-lines harness for the Apache POI formula evaluator (see ../README.md for the protocol).
//
// Each case: a fresh XSSFWorkbook with one sheet "Sheet1"; input cells are set with the typed
// setCellValue overloads (double / String / boolean, so text never gets parsed); the formula goes into
// Z100 via Cell.setCellFormula (leading '=' stripped) and is evaluated with
// XSSFFormulaEvaluator.evaluate(cell), which returns a CellValue without caching it in the workbook.
//
// Result mapping (CellValue.getCellType()):
//   NUMERIC -> {"t":"n"}  (dates are plain 1900-system serials; POI has no date type at this level)
//   STRING  -> {"t":"s"}, BOOLEAN -> {"t":"b"}
//   ERROR   -> {"t":"e","v":FormulaError.forInt(code).getString()}  (e.g. "#DIV/0!")
//   BLANK / null (formula refers to an empty cell) -> {"t":"n","v":0}
//   non-finite number -> {"t":"n","v":"NaN"|"Infinity"|"-Infinity"} (as harness/js; never matches)
// Exceptions are not spreadsheet values, so they are harness-level "err:..." strings:
//   NotImplementedException / NotImplementedFunctionException (POI's own way of saying a function
//   exists in Excel but has no POI implementation) -> "err:not implemented: <FUNC>"
//   FormulaParseException -> "err:parse: <msg>";  anything else -> "err:<Class>: <msg>".
// Per-case guard: every case runs on a worker thread with a CASE_TIMEOUT_S deadline; on expiry the
// case is "err:engine hang ..." and the worker is abandoned (Java cannot kill a thread); after
// MAX_ABANDONED abandoned workers the process exits after answering, and the driver restarts it.
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import org.apache.poi.ss.formula.FormulaParseException;
import org.apache.poi.ss.formula.eval.NotImplementedException;
import org.apache.poi.ss.formula.eval.NotImplementedFunctionException;
import org.apache.poi.ss.usermodel.*;
import org.apache.poi.ss.util.CellReference;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

public class PoiHarness {
    static final int CASE_TIMEOUT_S = 15;
    static final int MAX_ABANDONED = 2;
    static int abandoned = 0;
    static ExecutorService worker = newWorker();

    static ExecutorService newWorker() {
        return Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r, "poi-eval");
            t.setDaemon(true);
            return t;
        });
    }

    public static void main(String[] args) throws Exception {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), false, "UTF-8");
        // keep stdout protocol-only: anything a library prints goes to stderr
        System.setOut(System.err);
        String line;
        while ((line = in.readLine()) != null) {
            line = line.trim();
            if (line.isEmpty()) continue;
            String resp;
            try {
                Object req = new Json(line).parse();
                Map<?, ?> m = (Map<?, ?>) req;
                String op = String.valueOf(m.get("op"));
                if (op.equals("info")) {
                    resp = "{\"impl\":" + Json.str(implString()) + ",\"dialect\":\"excel\"}";
                } else if (op.equals("eval")) {
                    StringBuilder sb = new StringBuilder("{\"r\":[");
                    List<?> cases = (List<?>) m.get("cases");
                    for (int i = 0; i < cases.size(); i++) {
                        if (i > 0) sb.append(',');
                        sb.append(evalGuarded((Map<?, ?>) cases.get(i)));
                    }
                    resp = sb.append("]}").toString();
                } else {
                    resp = "{\"error\":" + Json.str("unknown op " + op) + "}";
                }
            } catch (Throwable t) {
                resp = "{\"error\":" + Json.str("bad request: " + t) + "}";
            }
            out.print(resp);
            out.print('\n');
            out.flush();
            if (abandoned >= MAX_ABANDONED) System.exit(3);
        }
    }

    static String implString() {
        Package p = XSSFWorkbook.class.getPackage();
        String v = p.getImplementationVersion();
        if (v == null) v = org.apache.poi.Version.getVersion();
        return "Apache POI " + v + " (XSSFWorkbook + XSSFFormulaEvaluator; Java " + System.getProperty("java.version") + ")";
    }

    static String evalGuarded(Map<?, ?> c) {
        Future<String> f = worker.submit(() -> evalCase(c));
        try {
            return f.get(CASE_TIMEOUT_S, TimeUnit.SECONDS);
        } catch (TimeoutException te) {
            f.cancel(true);
            worker.shutdownNow();
            worker = newWorker();
            abandoned++;
            return Json.str("err:engine hang (no result within " + CASE_TIMEOUT_S + " s)");
        } catch (ExecutionException ee) {
            return Json.str("err:" + describe(ee.getCause()));
        } catch (Throwable t) {
            return Json.str("err:" + describe(t));
        }
    }

    static String describe(Throwable t) {
        String s = t.getClass().getSimpleName() + ": " + t.getMessage();
        return s.length() > 300 ? s.substring(0, 300) : s;
    }

    static String evalCase(Map<?, ?> c) {
        String formula = String.valueOf(c.get("formula"));
        if (formula.startsWith("=")) formula = formula.substring(1);
        try (Workbook wb = new XSSFWorkbook()) {
            Sheet sh = wb.createSheet("Sheet1");
            Object cellsObj = c.get("cells");
            if (cellsObj instanceof Map) {
                for (Map.Entry<?, ?> e : ((Map<?, ?>) cellsObj).entrySet()) {
                    CellReference ref = new CellReference(String.valueOf(e.getKey()).replace("$", ""));
                    Row row = sh.getRow(ref.getRow());
                    if (row == null) row = sh.createRow(ref.getRow());
                    Cell cell = row.createCell(ref.getCol());
                    Object v = e.getValue();
                    if (v instanceof Double) cell.setCellValue((Double) v);
                    else if (v instanceof Boolean) cell.setCellValue((Boolean) v);
                    else if (v instanceof String) cell.setCellValue((String) v);
                    else if (v != null) return Json.str("err:unsupported input cell type " + v.getClass().getSimpleName());
                }
            }
            CellReference zref = new CellReference("Z100");
            Row row = sh.getRow(zref.getRow());
            if (row == null) row = sh.createRow(zref.getRow());
            Cell fc = row.createCell(zref.getCol());
            try {
                fc.setCellFormula(formula);
            } catch (FormulaParseException pe) {
                return Json.str("err:parse: " + pe.getMessage());
            }
            FormulaEvaluator ev = wb.getCreationHelper().createFormulaEvaluator();
            CellValue cv;
            try {
                cv = ev.evaluate(fc);
            } catch (NotImplementedException ne) {
                return Json.str("err:not implemented: " + nyiName(ne));
            } catch (RuntimeException re) {
                Throwable cause = re;
                while (cause != null) {
                    if (cause instanceof NotImplementedFunctionException)
                        return Json.str("err:not implemented: " + ((NotImplementedFunctionException) cause).getFunctionName());
                    if (cause instanceof NotImplementedException)
                        return Json.str("err:not implemented: " + nyiName((NotImplementedException) cause));
                    cause = cause.getCause();
                }
                return Json.str("err:" + describe(re));
            }
            return convert(cv);
        } catch (IOException ioe) {
            return Json.str("err:" + describe(ioe));
        }
    }

    static String nyiName(NotImplementedException ne) {
        Throwable t = ne;
        while (t != null) {
            if (t instanceof NotImplementedFunctionException)
                return ((NotImplementedFunctionException) t).getFunctionName();
            t = t.getCause();
        }
        return String.valueOf(ne.getMessage());
    }

    static String convert(CellValue cv) {
        if (cv == null) return "{\"t\":\"n\",\"v\":0}";
        switch (cv.getCellType()) {
            case NUMERIC: {
                double d = cv.getNumberValue();
                if (Double.isNaN(d) || Double.isInfinite(d)) // a non-finite number the engine returned (never matches)
                    return "{\"t\":\"n\",\"v\":" + Json.str(Double.isNaN(d) ? "NaN" : d > 0 ? "Infinity" : "-Infinity") + "}";
                if (d == 0) d = 0.0;
                return "{\"t\":\"n\",\"v\":" + Json.num(d) + "}";
            }
            case STRING:
                return "{\"t\":\"s\",\"v\":" + Json.str(cv.getStringValue()) + "}";
            case BOOLEAN:
                return "{\"t\":\"b\",\"v\":" + cv.getBooleanValue() + "}";
            case ERROR:
                return "{\"t\":\"e\",\"v\":" + Json.str(FormulaError.forInt(cv.getErrorValue()).getString()) + "}";
            case BLANK:
                return "{\"t\":\"n\",\"v\":0}";
            default:
                return Json.str("err:unknown result type " + cv.getCellType());
        }
    }

    // ---------------------------------------------------------------- minimal JSON
    static final class Json {
        final String s;
        int i = 0;

        Json(String s) { this.s = s; }

        Object parse() {
            Object v = value();
            ws();
            if (i != s.length()) throw new IllegalArgumentException("trailing data at " + i);
            return v;
        }

        void ws() { while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++; }

        Object value() {
            ws();
            char ch = s.charAt(i);
            if (ch == '{') {
                i++;
                Map<String, Object> m = new LinkedHashMap<>();
                ws();
                if (s.charAt(i) == '}') { i++; return m; }
                while (true) {
                    ws();
                    String k = string();
                    ws();
                    expect(':');
                    m.put(k, value());
                    ws();
                    if (s.charAt(i) == ',') { i++; continue; }
                    expect('}');
                    return m;
                }
            }
            if (ch == '[') {
                i++;
                List<Object> l = new ArrayList<>();
                ws();
                if (s.charAt(i) == ']') { i++; return l; }
                while (true) {
                    l.add(value());
                    ws();
                    if (s.charAt(i) == ',') { i++; continue; }
                    expect(']');
                    return l;
                }
            }
            if (ch == '"') return string();
            if (s.startsWith("true", i)) { i += 4; return Boolean.TRUE; }
            if (s.startsWith("false", i)) { i += 5; return Boolean.FALSE; }
            if (s.startsWith("null", i)) { i += 4; return null; }
            int st = i;
            while (i < s.length() && "+-0123456789.eE".indexOf(s.charAt(i)) >= 0) i++;
            if (st == i) throw new IllegalArgumentException("unexpected char at " + i);
            return Double.parseDouble(s.substring(st, i));
        }

        void expect(char c) {
            if (s.charAt(i) != c) throw new IllegalArgumentException("expected " + c + " at " + i);
            i++;
        }

        String string() {
            expect('"');
            StringBuilder b = new StringBuilder();
            while (true) {
                char ch = s.charAt(i++);
                if (ch == '"') return b.toString();
                if (ch != '\\') { b.append(ch); continue; }
                char e = s.charAt(i++);
                switch (e) {
                    case 'n': b.append('\n'); break;
                    case 't': b.append('\t'); break;
                    case 'r': b.append('\r'); break;
                    case 'b': b.append('\b'); break;
                    case 'f': b.append('\f'); break;
                    case 'u': b.append((char) Integer.parseInt(s.substring(i, i + 4), 16)); i += 4; break;
                    default: b.append(e);
                }
            }
        }

        static String num(double d) {
            if (d == Math.rint(d) && Math.abs(d) < 1e15) return Long.toString((long) d);
            return Double.toString(d); // shortest round-trip repr (JDK >= 19)
        }

        static String str(String v) {
            StringBuilder b = new StringBuilder("\"");
            for (int k = 0; k < v.length(); k++) {
                char ch = v.charAt(k);
                if (ch == '"' || ch == '\\') b.append('\\').append(ch);
                else if (ch < 0x20 || ch > 0x7e) b.append(String.format("\\u%04x", (int) ch));
                else b.append(ch);
            }
            return b.append('"').toString();
        }
    }
}
