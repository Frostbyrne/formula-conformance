// Apache POI POI-9: PPMT silently ignores fv and type; IPMT with fv/type returns #VALUE! (only the 4-argument form is implemented)
// Install (fresh, latest release 6.0.0 from Maven Central; Maven: org.apache.poi:poi-ooxml:6.0.0):
//   ./fetch.sh        (downloads poi, poi-ooxml, poi-ooxml-lite 6.0.0 + runtime deps into ./lib, sha1-checked)
// Run (JDK 17+):
//   /usr/lib/jvm/java-26-openjdk/bin/java -Dlog4j2.statusLoggerLevel=OFF -cp "lib/*" POI-9.java
// Public API only: XSSFWorkbook, Cell.setCellValue/setCellFormula, FormulaEvaluator.evaluate.
import org.apache.poi.ss.usermodel.*;
import org.apache.poi.ss.util.CellReference;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

public class Repro {
    // cells: alternating "A1", value (Double / String / Boolean)
    static void show(String formula, String expected, Object... cells) throws Exception {
        try (Workbook wb = new XSSFWorkbook()) {
            Sheet sh = wb.createSheet("Sheet1");
            for (int i = 0; i < cells.length; i += 2) {
                CellReference r = new CellReference((String) cells[i]);
                Row row = sh.getRow(r.getRow()) == null ? sh.createRow(r.getRow()) : sh.getRow(r.getRow());
                Cell c = row.createCell(r.getCol());
                Object v = cells[i + 1];
                if (v instanceof Double d) c.setCellValue(d);
                else if (v instanceof Boolean b) c.setCellValue(b);
                else c.setCellValue((String) v);
            }
            Cell f = sh.createRow(99).createCell(25);
            String got;
            try {
                f.setCellFormula(formula);
                CellValue cv = wb.getCreationHelper().createFormulaEvaluator().evaluate(f);
                got = cv == null ? "(blank)" : cv.getCellType() + " " + cv.formatAsString();
            } catch (Exception e) {
                got = e.getClass().getSimpleName() + ": " + e.getMessage();
            }
            System.out.println("=" + formula + (cells.length > 0 ? "   cells " + java.util.Arrays.toString(cells) : "")
                    + "\n    POI 6.0.0: " + got + "\n    expected:  " + expected);
        }
    }

    public static void main(String[] args) throws Exception {
        System.out.println("POI " + org.apache.poi.Version.getVersion() + ", Java " + System.getProperty("java.version"));
        show("PPMT(8%,10,24,10000,2000)", "-359.292174601 (fv=2000)");
        show("PPMT(8%,10,24,10000,0,1)", "-277.231616204516 (type=1)");
        show("PPMT(8%,10,24,10000)", "-299.410145500877 (4-argument form is right)");
        show("IPMT(5%/12,10,360,100000,0,1)", "-410.375128 (type=1)");
        show("IPMT(5%/12,10,360,100000,0)", "-412.085024265511");
    }
}
