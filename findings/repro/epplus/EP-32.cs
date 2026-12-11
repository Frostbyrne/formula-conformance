// Install/run (fresh NuGet download of EPPlus 8.7.3, .NET 10 SDK):
//   dotnet run EP-32.cs
// EP-32: IRR fails to converge from the default guess for a long level series (-1000 then 50 payments of 30) and returns #VALUE! (Visual Basic secant method, 40 iterations); Excel returns 1.72%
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
Show("IRR(A1:A51)", "0.017232181975748412 (exact case ex.financial.0061)", "A1", -1000.0, "A2", 30.0, "A3", 30.0, "A4", 30.0, "A5", 30.0, "A6", 30.0, "A7", 30.0, "A8", 30.0, "A9", 30.0, "A10", 30.0, "A11", 30.0, "A12", 30.0, "A13", 30.0, "A14", 30.0, "A15", 30.0, "A16", 30.0, "A17", 30.0, "A18", 30.0, "A19", 30.0, "A20", 30.0, "A21", 30.0, "A22", 30.0, "A23", 30.0, "A24", 30.0, "A25", 30.0, "A26", 30.0, "A27", 30.0, "A28", 30.0, "A29", 30.0, "A30", 30.0, "A31", 30.0, "A32", 30.0, "A33", 30.0, "A34", 30.0, "A35", 30.0, "A36", 30.0, "A37", 30.0, "A38", 30.0, "A39", 30.0, "A40", 30.0, "A41", 30.0, "A42", 30.0, "A43", 30.0, "A44", 30.0, "A45", 30.0, "A46", 30.0, "A47", 30.0, "A48", 30.0, "A49", 30.0, "A50", 30.0, "A51", 30.0);
Show("IRR(A1:A51,-0.5)", "0.017232181975748412 (exact case ex.financial.0062)", "A1", -1000.0, "A2", 30.0, "A3", 30.0, "A4", 30.0, "A5", 30.0, "A6", 30.0, "A7", 30.0, "A8", 30.0, "A9", 30.0, "A10", 30.0, "A11", 30.0, "A12", 30.0, "A13", 30.0, "A14", 30.0, "A15", 30.0, "A16", 30.0, "A17", 30.0, "A18", 30.0, "A19", 30.0, "A20", 30.0, "A21", 30.0, "A22", 30.0, "A23", 30.0, "A24", 30.0, "A25", 30.0, "A26", 30.0, "A27", 30.0, "A28", 30.0, "A29", 30.0, "A30", 30.0, "A31", 30.0, "A32", 30.0, "A33", 30.0, "A34", 30.0, "A35", 30.0, "A36", 30.0, "A37", 30.0, "A38", 30.0, "A39", 30.0, "A40", 30.0, "A41", 30.0, "A42", 30.0, "A43", 30.0, "A44", 30.0, "A45", 30.0, "A46", 30.0, "A47", 30.0, "A48", 30.0, "A49", 30.0, "A50", 30.0, "A51", 30.0);
Show("IRR(A1:A51,0.02)", "0.017232181975748412 (converges with a closer guess)", "A1", -1000.0, "A2", 30.0, "A3", 30.0, "A4", 30.0, "A5", 30.0, "A6", 30.0, "A7", 30.0, "A8", 30.0, "A9", 30.0, "A10", 30.0, "A11", 30.0, "A12", 30.0, "A13", 30.0, "A14", 30.0, "A15", 30.0, "A16", 30.0, "A17", 30.0, "A18", 30.0, "A19", 30.0, "A20", 30.0, "A21", 30.0, "A22", 30.0, "A23", 30.0, "A24", 30.0, "A25", 30.0, "A26", 30.0, "A27", 30.0, "A28", 30.0, "A29", 30.0, "A30", 30.0, "A31", 30.0, "A32", 30.0, "A33", 30.0, "A34", 30.0, "A35", 30.0, "A36", 30.0, "A37", 30.0, "A38", 30.0, "A39", 30.0, "A40", 30.0, "A41", 30.0, "A42", 30.0, "A43", 30.0, "A44", 30.0, "A45", 30.0, "A46", 30.0, "A47", 30.0, "A48", 30.0, "A49", 30.0, "A50", 30.0, "A51", 30.0);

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
