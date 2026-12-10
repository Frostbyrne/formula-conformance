// Install/run (fresh NuGet download of the latest release, NPOI 2.8.1, .NET 10 SDK):
//   dotnet run NP-7.cs
// NP-7: IRR uses 20 undamped Newton steps from the guess: Microsoft's own IRR example converges to the spurious root -1.385 instead of -0.4435, and IRR({-100,1}) / IRR(...,-0.5) give #NUM!
#:package NPOI@2.8.1
#:property PublishAot=false
#:property NoWarn=NU1902;NU1903
using NPOI.SS.UserModel;
using NPOI.SS.Util;
using NPOI.XSSF.UserModel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
Console.WriteLine($"NPOI {typeof(XSSFWorkbook).Assembly.GetName().Version}, .NET {Environment.Version}");
Show("IRR(A1:A3)", "-0.44350694133474 (Microsoft IRR example: -44%)", "A1", -70000.0, "A2", 12000.0, "A3", 15000.0);
Show("IRR(A1:A2)", "-0.99", "A1", -100.0, "A2", 1.0);
Show("IRR(A1:A5)", "-0.0212448482734108 (Microsoft IRR example: -2%; correct)", "A1", -70000.0, "A2", 12000.0, "A3", 15000.0, "A4", 18000.0, "A5", 21000.0);
Show("IRR(A1:A51,-0.5)", "0.0172321819757484 (exact case ex.financial.0062: guess -0.5)", "A1", -1000.0, "A2", 30.0, "A3", 30.0, "A4", 30.0, "A5", 30.0, "A6", 30.0, "A7", 30.0, "A8", 30.0, "A9", 30.0, "A10", 30.0, "A11", 30.0, "A12", 30.0, "A13", 30.0, "A14", 30.0, "A15", 30.0, "A16", 30.0, "A17", 30.0, "A18", 30.0, "A19", 30.0, "A20", 30.0, "A21", 30.0, "A22", 30.0, "A23", 30.0, "A24", 30.0, "A25", 30.0, "A26", 30.0, "A27", 30.0, "A28", 30.0, "A29", 30.0, "A30", 30.0, "A31", 30.0, "A32", 30.0, "A33", 30.0, "A34", 30.0, "A35", 30.0, "A36", 30.0, "A37", 30.0, "A38", 30.0, "A39", 30.0, "A40", 30.0, "A41", 30.0, "A42", 30.0, "A43", 30.0, "A44", 30.0, "A45", 30.0, "A46", 30.0, "A47", 30.0, "A48", 30.0, "A49", 30.0, "A50", 30.0, "A51", 30.0);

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
