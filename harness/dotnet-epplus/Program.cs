// EPPlus formula harness: JSON-lines protocol of ../README.md on stdin/stdout.
//
// Licence: EPPlus 5+ is dual-licensed (PolyForm Noncommercial 1.0.0 / commercial).  This is a
// non-commercial research and testing project, so the harness sets the non-commercial organisation
// licence mode before any ExcelPackage is created:
//   ExcelPackage.License.SetNonCommercialOrganization("formula-conformance")
//
// Per case: fresh ExcelPackage with one worksheet "Sheet1"; input cells set through
// ExcelRange.Value with a typed object (double / string / bool, so text is never parsed); the formula
// goes into Z100 via ExcelRange.Formula (leading '=' stripped), the worksheet is calculated with
// ExcelWorksheet.Calculate() (default ExcelCalculationOption) and ExcelRange.Value is read back.
//   ExcelErrorValue -> t:e with the Excel error text (ExcelErrorValue.ToString(), e.g. "#DIV/0!")
//   double / other numeric types -> t:n; string -> t:s; bool -> t:b; null -> number 0
//   DateTime -> t:n via DateTime.ToOADate() (1900 system serial; none occurred)
//   anything else, and any exception -> "err:<Type>: <msg>" (never translated into a spreadsheet error)
// Usage:
//   dotnet harness.dll [--case-timeout <seconds>]   (default 15)
using System.Reflection;
using System.Text;
using System.Text.Json;
using OfficeOpenXml;

static class Program
{
    const string FormulaCell = "Z100";
    static double caseTimeoutSec = 15;
    static string implName;

    static int Main(string[] args)
    {
        for (int i = 0; i + 1 < args.Length; i++)
            if (args[i] == "--case-timeout") caseTimeoutSec = double.Parse(args[i + 1], System.Globalization.CultureInfo.InvariantCulture);
        // Fixed process culture (EPPlus formats/parses text with the current culture); ICU enabled.
        var ci = System.Globalization.CultureInfo.GetCultureInfo("en-US");
        System.Globalization.CultureInfo.DefaultThreadCurrentCulture = ci;
        System.Globalization.CultureInfo.DefaultThreadCurrentUICulture = ci;
        System.Globalization.CultureInfo.CurrentCulture = ci;
        System.Globalization.CultureInfo.CurrentUICulture = ci;
        ExcelPackage.License.SetNonCommercialOrganization("formula-conformance");
        var asm = typeof(ExcelPackage).Assembly;
        var ver = asm.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion ?? asm.GetName().Version.ToString();
        int plus = ver.IndexOf('+');
        if (plus >= 0) ver = ver.Substring(0, plus);
        implName = "EPPlus " + ver + " (ExcelPackage + ExcelWorksheet.Calculate; .NET " + Environment.Version + ")";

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
        try
        {
            using var pkg = new ExcelPackage();
            var ws = pkg.Workbook.Worksheets.Add("Sheet1");
            if (c.TryGetProperty("cells", out var cells) && cells.ValueKind == JsonValueKind.Object)
            {
                foreach (var p in cells.EnumerateObject())
                {
                    var addr = p.Name.Replace("$", "");
                    switch (p.Value.ValueKind)
                    {
                        case JsonValueKind.Number: ws.Cells[addr].Value = p.Value.GetDouble(); break;
                        case JsonValueKind.String: ws.Cells[addr].Value = p.Value.GetString(); break;  // string cell, not parsed
                        case JsonValueKind.True: ws.Cells[addr].Value = true; break;
                        case JsonValueKind.False: ws.Cells[addr].Value = false; break;
                        case JsonValueKind.Null: break;
                        default: return Res.Error("unsupported cell value kind " + p.Value.ValueKind);
                    }
                }
            }
            var fc = ws.Cells[FormulaCell];
            try { fc.Formula = formula; }
            catch (Exception e) { return Res.Error("set formula: " + Describe(e)); }
            try { ws.Calculate(); }
            catch (Exception e) { return Res.Error("calculate: " + Describe(Unwrap(e))); }
            return Map(fc.Value);
        }
        catch (Exception e) { return Res.Error(Describe(Unwrap(e))); }
    }

    static Exception Unwrap(Exception e)
    {
        while ((e is TargetInvocationException || e is AggregateException) && e.InnerException != null) e = e.InnerException;
        return e;
    }

    static Res Map(object v)
    {
        switch (v)
        {
            case null: return new Res { T = 'n', N = 0 };
            case ExcelErrorValue ev: return new Res { T = 'e', S = ev.ToString() };
            case double d: return new Res { T = 'n', N = d };
            case string s: return new Res { T = 's', S = s };
            case bool b: return new Res { T = 'b', B = b };
            case DateTime dt: return new Res { T = 'n', N = dt.ToOADate() };
            case float or decimal or int or long or short or byte or uint or ulong or ushort or sbyte:
                return new Res { T = 'n', N = Convert.ToDouble(v, System.Globalization.CultureInfo.InvariantCulture) };
            default: return Res.Error("unexpected result type " + v.GetType().FullName);
        }
    }
}
