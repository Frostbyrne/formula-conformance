// Install/run (fresh NuGet download of the latest release, ClosedXML 0.105.1, .NET 10 SDK):
//   dotnet run CX-8.cs
// CX-8: YEARFRAC basis 0 of identical end-of-February dates is not 0
#:package ClosedXML@0.105.1
#:property PublishAot=false
using ClosedXML.Excel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
string[] formulas = {
    @"YEARFRAC(DATE(2019,2,28),DATE(2019,2,28))",
    @"YEARFRAC(DATE(2024,2,29),DATE(2024,2,29))",
    @"YEARFRAC(DATE(2019,3,1),DATE(2019,3,1))"
};
foreach (var f in formulas)
{
    using var wb = new XLWorkbook();
    var ws = wb.AddWorksheet("Sheet1");
    var cell = ws.Cell("A1");
    cell.FormulaA1 = f;
    try
    {
        var v = cell.Value;
        Console.WriteLine($"={f} -> {v.Type} {(v.IsNumber ? v.GetNumber().ToString("R", CultureInfo.InvariantCulture) : v.ToString())}");
    }
    catch (Exception e)
    {
        Console.WriteLine($"={f} -> THROWS {e.GetType().Name}: {e.Message}");
    }
}
