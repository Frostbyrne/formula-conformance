// ClosedXML formula harness: JSON-lines protocol of ../README.md on stdin/stdout.
//
// Per case: fresh XLWorkbook with one sheet "Sheet1"; input cells set through IXLCell.Value
// (number -> Number, string -> Text verbatim, bool -> Boolean); the formula is assigned to
// Z100 via IXLCell.FormulaA1 and the result read back through IXLCell.Value (which makes
// ClosedXML evaluate the dirty formula).  Usage:
//   dotnet harness.dll [--case-timeout <seconds>]   (default 15)
using System.Reflection;
using System.Text;
using System.Text.Json;
using ClosedXML.Excel;

static class Program
{
    const string FormulaCell = "Z100";
    static double caseTimeoutSec = 15;
    static string implName;

    static int Main(string[] args)
    {
        for (int i = 0; i + 1 < args.Length; i++)
            if (args[i] == "--case-timeout") caseTimeoutSec = double.Parse(args[i + 1], System.Globalization.CultureInfo.InvariantCulture);
        // Fixed process culture (ClosedXML parses/format text with the current culture); ICU enabled.
        var ci = System.Globalization.CultureInfo.GetCultureInfo("en-US");
        System.Globalization.CultureInfo.DefaultThreadCurrentCulture = ci;
        System.Globalization.CultureInfo.DefaultThreadCurrentUICulture = ci;
        System.Globalization.CultureInfo.CurrentCulture = ci;
        System.Globalization.CultureInfo.CurrentUICulture = ci;
        var asm = typeof(XLWorkbook).Assembly;
        var ver = asm.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion ?? asm.GetName().Version.ToString();
        int plus = ver.IndexOf('+');
        if (plus >= 0) ver = ver.Substring(0, plus);
        implName = "ClosedXML " + ver;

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
        using var wb = new XLWorkbook();
        var ws = wb.AddWorksheet("Sheet1");
        if (c.TryGetProperty("cells", out var cells) && cells.ValueKind == JsonValueKind.Object)
        {
            foreach (var p in cells.EnumerateObject())
            {
                var cell = ws.Cell(p.Name);
                switch (p.Value.ValueKind)
                {
                    case JsonValueKind.Number: cell.Value = p.Value.GetDouble(); break;
                    case JsonValueKind.String: cell.Value = p.Value.GetString(); break;  // Text, not parsed
                    case JsonValueKind.True: cell.Value = true; break;
                    case JsonValueKind.False: cell.Value = false; break;
                    case JsonValueKind.Null: break;
                    default: return Res.Error("unsupported cell value kind " + p.Value.ValueKind);
                }
            }
        }
        var fc = ws.Cell(FormulaCell);
        string body = formula.StartsWith("=") ? formula.Substring(1) : formula;
        try
        {
            fc.FormulaA1 = body;
        }
        catch (Exception e) { return Res.Error("set formula: " + Describe(e)); }
        XLCellValue v;
        try
        {
            v = fc.Value;
        }
        catch (Exception e) { return Res.Error("evaluate: " + Describe(e)); }
        return Map(v);
    }

    static Res Map(XLCellValue v)
    {
        switch (v.Type)
        {
            case XLDataType.Blank: return new Res { T = 'n', N = 0 };
            case XLDataType.Number: return new Res { T = 'n', N = v.GetNumber() };
            case XLDataType.Text: return new Res { T = 's', S = v.GetText() };
            case XLDataType.Boolean: return new Res { T = 'b', B = v.GetBoolean() };
            case XLDataType.DateTime:
            case XLDataType.TimeSpan:
                return new Res { T = 'n', N = v.GetUnifiedNumber() };  // ClosedXML's own serial conversion
            case XLDataType.Error: return new Res { T = 'e', S = ErrorText(v.GetError()) };
            default: return Res.Error("unknown value type " + v.Type);
        }
    }

    static string ErrorText(XLError e) => e switch
    {
        XLError.NullValue => "#NULL!",
        XLError.DivisionByZero => "#DIV/0!",
        XLError.IncompatibleValue => "#VALUE!",
        XLError.CellReference => "#REF!",
        XLError.NameNotRecognized => "#NAME?",
        XLError.NumberInvalid => "#NUM!",
        XLError.NoValueAvailable => "#N/A",
        _ => "#" + e.ToString(),
    };
}
