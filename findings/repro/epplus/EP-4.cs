// Install/run (fresh NuGet download of EPPlus 8.7.3, .NET 10 SDK):
//   dotnet run EP-4.cs
// EP-4: INT returns 2147483647 (or -2147483648) for any number outside the 32-bit integer range: the result is cast with (int)Math.Floor(x)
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
Show("INT(3000000000.5)", "3000000000");
Show("INT(-3000000000.5)", "-3000000001");
Show("INT(1E+15)", "1E+15 (exact case ex.rounding.0065)");
Show("INT(2147483647.5)", "2147483647");
Show("INT(2147483648)", "2147483648");
Show("TRUNC(3000000000.5)", "3000000000 (TRUNC with one argument uses Math.Truncate and is right)");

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
