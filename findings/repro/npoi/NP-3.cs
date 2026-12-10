// Install/run (fresh NuGet download of the latest release, NPOI 2.8.1, .NET 10 SDK):
//   dotnet run NP-3.cs
// NP-3: ROUND/ROUNDUP/ROUNDDOWN overflow: ROUND with num_digits <= -10 multiplies by int.MaxValue instead of 10^n, ROUND of |x| >= 7.9E+28 or with num_digits > 28 throws, ROUNDUP/ROUNDDOWN(x,0) wrap at 2^63
#:package NPOI@2.8.1
#:property PublishAot=false
#:property NoWarn=NU1902;NU1903
using NPOI.SS.UserModel;
using NPOI.SS.Util;
using NPOI.XSSF.UserModel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
Console.WriteLine($"NPOI {typeof(XSSFWorkbook).Assembly.GetName().Version}, .NET {Environment.Version}");
Show("ROUND(12345678901,-10)", "10000000000");
Show("ROUND(1E+20,-19)", "1E+20");
Show("ROUND(1E+300,-299)", "1E+300 (exact case ex.rounding.0025)");
Show("ROUND(1E+30,0)", "1E+30");
Show("ROUND(1.5,30)", "1.5");
Show("ROUNDUP(1E+30,0)", "1E+30");
Show("ROUNDDOWN(1E+30,0)", "1E+30");
Show("ROUNDDOWN(12345678901,-10)", "10000000000 (correct: ROUNDDOWN with num_digits != 0 uses BigDecimal)");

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
