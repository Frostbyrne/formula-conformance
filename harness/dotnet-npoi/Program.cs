// NPOI formula harness: JSON-lines protocol of ../README.md on stdin/stdout.
//
// Per case: fresh XSSFWorkbook with one sheet "Sheet1"; input cells set with the typed
// ICell.SetCellValue overloads (double / string / bool, so text is never parsed); the formula goes
// into Z100 via ICell.SetCellFormula (leading '=' stripped) and is evaluated with
// XSSFFormulaEvaluator.Evaluate(cell) (IFormulaEvaluator), which returns a CellValue without caching
// it in the workbook.  NPOI is a C# port of Apache POI, so the exception conventions mirror POI:
//   NotImplementedException / NotImplementedFunctionException -> "err:not implemented: <FUNC>"
//   FormulaParseException -> "err:parse: <msg>";  anything else -> "err:<Type>: <msg>".
// Usage:
//   dotnet harness.dll [--case-timeout <seconds>]   (default 15)
using System.Reflection;
using System.Text;
using System.Text.Json;
using NPOI.SS.Formula;
using NPOI.SS.Formula.Eval;
using NPOI.SS.UserModel;
using NPOI.SS.Util;
using NPOI.XSSF.UserModel;

static class Program
{
    const string FormulaCell = "Z100";
    static double caseTimeoutSec = 15;
    static string implName;

    static int Main(string[] args)
    {
        for (int i = 0; i + 1 < args.Length; i++)
            if (args[i] == "--case-timeout") caseTimeoutSec = double.Parse(args[i + 1], System.Globalization.CultureInfo.InvariantCulture);
        // Fixed process culture (NPOI formats/parses some text with the current culture); ICU enabled.
        var ci = System.Globalization.CultureInfo.GetCultureInfo("en-US");
        System.Globalization.CultureInfo.DefaultThreadCurrentCulture = ci;
        System.Globalization.CultureInfo.DefaultThreadCurrentUICulture = ci;
        System.Globalization.CultureInfo.CurrentCulture = ci;
        System.Globalization.CultureInfo.CurrentUICulture = ci;
        var asm = typeof(XSSFWorkbook).Assembly;
        var ver = asm.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion ?? asm.GetName().Version.ToString();
        int plus = ver.IndexOf('+');
        if (plus >= 0) ver = ver.Substring(0, plus);
        implName = "NPOI " + ver + " (XSSFWorkbook + XSSFFormulaEvaluator; .NET " + Environment.Version + ")";

        var stdin = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false));
        var stdout = new StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false)) { AutoFlush = false, NewLine = "\n" };
        string line;
        while ((line = stdin.ReadLine()) != null)
        {
            if (line.Trim().Length == 0) continue;
            bool poisoned = false;
            string resp;
            try
            {
                using var doc = JsonDocument.Parse(line);
                var root = doc.RootElement;
                string op = root.TryGetProperty("op", out var opEl) ? opEl.GetString() : null;
                if (op == "info")
                    resp = WriteObj(w => { w.WriteString("impl", implName); w.WriteString("dialect", "excel"); });
                else if (op == "eval")
                    resp = Eval(root.GetProperty("cases"), ref poisoned);
                else
                    resp = WriteObj(w => w.WriteString("error", "unknown op"));
            }
            catch (Exception e)
            {
                resp = WriteObj(w => w.WriteString("error", "bad request: " + Short(e.Message)));
            }
            stdout.WriteLine(resp);
            stdout.Flush();
            // A case that overran its timeout leaves a runaway thread behind: exit so the
            // driver starts a fresh process for the next batch.
            if (poisoned) { Environment.Exit(0); }
        }
        return 0;
    }

    static string WriteObj(Action<Utf8JsonWriter> body)
    {
        using var ms = new MemoryStream();
        using (var w = new Utf8JsonWriter(ms, new JsonWriterOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping }))
        {
            w.WriteStartObject();
            body(w);
            w.WriteEndObject();
        }
        return Encoding.UTF8.GetString(ms.ToArray());
    }

    // result: either a string ("err:...") or (t, value)
    sealed class Res
    {
        public string Err; public char T; public double N; public string S; public bool B;
        public static Res Error(string m) => new Res { Err = "err:" + m };
    }

    static string Eval(JsonElement cases, ref bool poisoned)
    {
        var results = new List<Res>();
        foreach (var c in cases.EnumerateArray())
        {
            // Later cases still run after a timeout (the runaway thread competes for the core);
            // the process exits after answering the batch.
            Res r;
            var task = Task.Factory.StartNew(() => EvalOne(c), CancellationToken.None,
                TaskCreationOptions.LongRunning, TaskScheduler.Default);
            try
            {
                if (task.Wait(TimeSpan.FromSeconds(caseTimeoutSec))) r = task.Result;
                else { r = Res.Error("timeout after " + caseTimeoutSec + " s"); poisoned = true; }
            }
            catch (AggregateException ae) { r = Res.Error("exception " + Describe(ae.InnerException)); }
            results.Add(r);
        }
        return WriteObj(w =>
        {
            w.WriteStartArray("r");
            foreach (var r in results)
            {
                if (r.Err != null) { w.WriteStringValue(r.Err); continue; }
                w.WriteStartObject();
                w.WriteString("t", r.T.ToString());
                switch (r.T)
                {
                    case 'n':
                        if (double.IsFinite(r.N)) w.WriteNumber("v", r.N == 0 ? 0.0 : r.N);
                        else w.WriteString("v", double.IsNaN(r.N) ? "NaN" : (r.N > 0 ? "Infinity" : "-Infinity"));
                        break;
                    case 's': w.WriteString("v", r.S); break;
                    case 'b': w.WriteBoolean("v", r.B); break;
                    case 'e': w.WriteString("v", r.S); break;
                }
                w.WriteEndObject();
            }
            w.WriteEndArray();
        });
    }

    static string Describe(Exception e)
    {
        if (e == null) return "null";
        return e.GetType().Name + ": " + Short(e.Message);
    }

    static string Short(string s)
    {
        s = (s ?? "").Replace('\n', ' ').Replace('\r', ' ');
        return s.Length > 200 ? s.Substring(0, 200) : s;
    }

    static Res EvalOne(JsonElement c)
    {
        string formula = c.GetProperty("formula").GetString();
        if (formula.StartsWith("=")) formula = formula.Substring(1);
        using var wb = new XSSFWorkbook();
        var sh = wb.CreateSheet("Sheet1");
        if (c.TryGetProperty("cells", out var cells) && cells.ValueKind == JsonValueKind.Object)
        {
            foreach (var p in cells.EnumerateObject())
            {
                var cref = new CellReference(p.Name.Replace("$", ""));
                var row = sh.GetRow(cref.Row) ?? sh.CreateRow(cref.Row);
                var cell = row.CreateCell(cref.Col);
                switch (p.Value.ValueKind)
                {
                    case JsonValueKind.Number: cell.SetCellValue(p.Value.GetDouble()); break;
                    case JsonValueKind.String: cell.SetCellValue(p.Value.GetString()); break;  // string cell, not parsed
                    case JsonValueKind.True: cell.SetCellValue(true); break;
                    case JsonValueKind.False: cell.SetCellValue(false); break;
                    case JsonValueKind.Null: break;
                    default: return Res.Error("unsupported cell value kind " + p.Value.ValueKind);
                }
            }
        }
        var zref = new CellReference(FormulaCell);
        var zrow = sh.GetRow(zref.Row) ?? sh.CreateRow(zref.Row);
        var fc = zrow.CreateCell(zref.Col);
        try
        {
            fc.SetCellFormula(formula);
        }
        catch (FormulaParseException pe) { return Res.Error("parse: " + Short(pe.Message)); }
        catch (Exception e) { return Res.Error("set formula: " + Describe(e)); }
        IFormulaEvaluator ev = wb.GetCreationHelper().CreateFormulaEvaluator();
        CellValue cv;
        try
        {
            cv = ev.Evaluate(fc);
        }
        catch (Exception e)
        {
            for (var x = e; x != null; x = x.InnerException)
            {
                if (x is NotImplementedFunctionException nf) return Res.Error("not implemented: " + nf.FunctionName);
                if (x is NotImplementedException ni) return Res.Error("not implemented: " + NyiName(ni));
            }
            return Res.Error(Describe(e));
        }
        return Map(cv);
    }

    static string NyiName(Exception ne)
    {
        for (var x = ne; x != null; x = x.InnerException)
            if (x is NotImplementedFunctionException nf) return nf.FunctionName;
        return Short(ne.Message);
    }

    static Res Map(CellValue cv)
    {
        if (cv == null) return new Res { T = 'n', N = 0 };
        switch (cv.CellType)
        {
            case CellType.Numeric: return new Res { T = 'n', N = cv.NumberValue };
            case CellType.String: return new Res { T = 's', S = cv.StringValue };
            case CellType.Boolean: return new Res { T = 'b', B = cv.BooleanValue };
            case CellType.Error: return new Res { T = 'e', S = FormulaError.ForInt(cv.ErrorValue).String };
            case CellType.Blank: return new Res { T = 'n', N = 0 };
            default: return Res.Error("unknown result type " + cv.CellType);
        }
    }
}
