// Install/run (fresh NuGet download of the latest release, NPOI 2.8.1, .NET 10 SDK):
//   dotnet run NP-12.cs
// NP-12: NORM.S.DIST(z,cumulative) always returns #VALUE! (only the 1-argument NORMSDIST form is implemented)
// Inherited from Apache POI: same defect as POI-1 in findings/poi.md (NPOI is a C# port of POI).
#:package NPOI@2.8.1
#:property PublishAot=false
#:property NoWarn=NU1902;NU1903
using NPOI.SS.UserModel;
using NPOI.SS.Util;
using NPOI.XSSF.UserModel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
Console.WriteLine($"NPOI {typeof(XSSFWorkbook).Assembly.GetName().Version}, .NET {Environment.Version}");
Show("NORM.S.DIST(1,TRUE)", "0.841344746068543");
Show("NORM.S.DIST(1.333333,TRUE)", "0.908788726 (Microsoft NORM.S.DIST example)");
Show("NORM.S.DIST(1.333333,FALSE)", "0.164010148 (Microsoft NORM.S.DIST example)");

static void Show(string formula, string expected, params object[] cells)
{
    using var wb = new XSSFWorkbook();
    var sh = wb.CreateSheet("Sheet1");
    for (int i = 0; i < cells.Length; i += 2)
    {
        var r = new CellReference((string)cells[i]);
        var c = (sh.GetRow(r.Row) ?? sh.CreateRow(r.Row)).CreateCell(r.Col);
        switch (cells[i + 1]) { case double d: c.SetCellValue(d); break; case bool b: c.SetCellValue(b); break; default: c.SetCellValue((string)cells[i + 1]); break; }
    }
    var f = sh.CreateRow(99).CreateCell(25);
    string got;
    try
    {
        f.SetCellFormula(formula);
        var v = wb.GetCreationHelper().CreateFormulaEvaluator().Evaluate(f);
        got = v == null ? "(blank)" : v.CellType switch
        {
            CellType.Numeric => "Numeric " + v.NumberValue.ToString("R", CultureInfo.InvariantCulture),
            CellType.String => "String \"" + v.StringValue + "\"",
            CellType.Boolean => "Boolean " + (v.BooleanValue ? "TRUE" : "FALSE"),
            CellType.Error => "Error " + FormulaError.ForInt(v.ErrorValue).String,
            _ => v.CellType.ToString()
        };
    }
    catch (Exception e) { got = "THROWS " + e.GetType().FullName + ": " + e.Message.Split('\n')[0]; }
    var cs = cells.Length > 0 ? "   cells " + string.Join(", ", Enumerable.Range(0, cells.Length / 2).Select(i => cells[2 * i] + "=" + (cells[2 * i + 1] is string s ? "\"" + s + "\"" : Convert.ToString(cells[2 * i + 1], CultureInfo.InvariantCulture)))) : "";
    Console.WriteLine("=" + formula + cs + "\n    NPOI:     " + got + "\n    expected: " + expected);
}
