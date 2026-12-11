// Install/run (fresh NuGet download of EPPlus 8.7.3, .NET 10 SDK):
//   dotnet run EP-9.cs
// EP-9: Fractional integer arguments are rounded half-to-even (Convert.ToInt32 in ArgToInt) instead of truncated: DATE(2024,1.5,1) is February, EDATE(d,1.5) adds two months, LEFT("Hello",2.9) = "Hel", REPT("X",3.5) = "XXXX"
#:package EPPlus@8.7.3
#:property PublishAot=false
using System.Globalization;
using System.Reflection;
using OfficeOpenXml;

// EPPlus 5+ is PolyForm Noncommercial / commercial; this reproducer is non-commercial research and testing.
ExcelPackage.License.SetNonCommercialOrganization("formula-conformance");
CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
var asm = typeof(ExcelPackage).Assembly;
Console.WriteLine($"EPPlus {asm.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion.Split('+')[0]}, .NET {Environment.Version}");
Show("DATE(2024,1.5,1)", "45292 (2024-01-01; month truncated to 1)");
Show("DATE(2024.9,1.9,1.9)", "45292 (exact case ex.date.0024)");
Show("EDATE(DATE(2024,1,15),1.9)", "45337 (2024-02-15; exact case ex.date.0036)");
Show("EDATE(DATE(2024,1,15),1.5)", "45337 (2024-02-15)");
Show("EOMONTH(DATE(2024,1,15),2.7)", "45382 (2024-03-31; exact case ex.date.0048)");
Show("LEFT(\"Hello\",2.9)", "\"He\" (OpenFormula case of.text.0972)");
Show("MID(\"123456789\",2.9,1)", "\"2\" (OpenFormula case of.text.0987)");
Show("REPT(\"X\",3.5)", "\"XXX\"");
Show("FIND(\"b\",\"bbbb\",2.9)", "2 (OpenFormula case of.text.0959)");
Show("ROUND(1/3,2.9)", "0.33 (OpenFormula case of.rounding.0529)");
Show("REPT(\"X\",2.5)", "\"XX\" (2.5 rounds to even 2, so this one is right)");

static void Show(string formula, string expected, params object[] cells)
{
    using var package = new ExcelPackage();
    var ws = package.Workbook.Worksheets.Add("Sheet1");
    for (int i = 0; i < cells.Length; i += 2) ws.Cells[(string)cells[i]].Value = cells[i + 1];
    string got;
    try
    {
        ws.Cells["Z100"].Formula = formula;
        ws.Calculate();
        var v = ws.Cells["Z100"].Value;
        got = v switch
        {
            null => "(blank)",
            ExcelErrorValue e => "Error " + e.ToString(),
            double d => "Number " + d.ToString("R", CultureInfo.InvariantCulture),
            string s => "Text \"" + new string(s.Select(c => char.IsControl(c) ? '?' : c).ToArray()) + "\"" + (s.Any(char.IsSurrogate) || s.Any(c => c > 0x7E) || s.Any(char.IsControl) ? " (code points " + string.Join(" ", EnumerateCodePoints(s)) + ")" : ""),
            bool b => "Boolean " + (b ? "TRUE" : "FALSE"),
            _ => v.GetType().Name + " " + Convert.ToString(v, CultureInfo.InvariantCulture)
        };
    }
    catch (Exception e) { got = "THROWS " + e.GetType().FullName + ": " + e.Message.Split('\n')[0]; }
    var cs = cells.Length > 0 ? "   cells " + (cells.Length > 8 ? cells[0] + ".." + cells[cells.Length - 2] + " (" + cells.Length / 2 + " cells: " + string.Join(",", Enumerable.Range(0, cells.Length / 2).Select(i => Convert.ToString(cells[2 * i + 1], CultureInfo.InvariantCulture))) + ")" : string.Join(", ", Enumerable.Range(0, cells.Length / 2).Select(i => cells[2 * i] + "=" + (cells[2 * i + 1] is string s ? "\"" + s + "\"" : cells[2 * i + 1] is bool bb ? (bb ? "TRUE" : "FALSE") : Convert.ToString(cells[2 * i + 1], CultureInfo.InvariantCulture))))) : "";
    Console.WriteLine("=" + formula + cs + "\n    EPPlus:   " + got + "\n    expected: " + expected);
}

static IEnumerable<string> EnumerateCodePoints(string s)
{
    for (int i = 0; i < s.Length; i++)
    {
        if (char.IsHighSurrogate(s[i]) && i + 1 < s.Length && char.IsLowSurrogate(s[i + 1])) { yield return "U+" + char.ConvertToUtf32(s[i], s[i + 1]).ToString("X4"); i++; }
        else yield return "U+" + ((int)s[i]).ToString("X4");
    }
}
