// Install/run (fresh NuGet download of the latest release, NPOI 2.8.1, .NET 10 SDK):
//   dotnet run NP-14.cs
// NP-14: The formula parser rejects function names whose dotted parts both look like column letters (VAR.P, VAR.S, T.INV, F.INV.RT): "Dotted range ... must have exactly 2 dots"
// Inherited from Apache POI: same defect as POI-3 in findings/poi.md (NPOI is a C# port of POI).
#:package NPOI@2.8.1
#:property PublishAot=false
#:property NoWarn=NU1902;NU1903
using NPOI.SS.UserModel;
using NPOI.SS.Util;
using NPOI.XSSF.UserModel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
Console.WriteLine($"NPOI {typeof(XSSFWorkbook).Assembly.GetName().Version}, .NET {Environment.Version}");
Show("VAR.P(1,2,3)", "0.666666666666667");
Show("_xlfn.VAR.P(1,2,3)", "0.666666666666667 (same function with the file-format prefix)");
Show("T.INV(0.75,2)", "0.816496580927726 (must at least parse)");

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
