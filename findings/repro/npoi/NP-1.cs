// Install/run (fresh NuGet download of the latest release, NPOI 2.8.1, .NET 10 SDK):
//   dotnet run NP-1.cs
// NP-1: Arithmetic operators +, - and / throw System.OverflowException out of Evaluate when an operand or the result is beyond +/-7.9E+28 (decimal range); IFERROR/ISERROR cannot catch it
#:package NPOI@2.8.1
#:property PublishAot=false
#:property NoWarn=NU1902;NU1903
using NPOI.SS.UserModel;
using NPOI.SS.Util;
using NPOI.XSSF.UserModel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
Console.WriteLine($"NPOI {typeof(XSSFWorkbook).Assembly.GetName().Version}, .NET {Environment.Version}");
Show("1E+28+1", "1E+28");
Show("1E+29+1", "1E+29");
Show("1E+30-1", "1E+30");
Show("1E+30/2", "5E+29");
Show("1E+30*2", "2E+30 (MultiplyEval catches OverflowException and falls back to double)");
Show("A1+B1=A1", "TRUE (excel-documented case xl.numeric.0058)", "A1", 1.2E+200, "B1", 1E+100);
Show("2^100+1", "1.2676506002282294E+30");
Show("IFERROR(1E+30+1,\"overflow\")", "1E+30");
Show("ISERROR(1E+30+1)", "FALSE");
Show("SUM(1E+30,1)", "1E+30 (SUM does not go through AddEval)");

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
