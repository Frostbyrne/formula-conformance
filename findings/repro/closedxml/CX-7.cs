// Install/run (fresh NuGet download of the latest release, ClosedXML 0.105.1, .NET 10 SDK):
//   dotnet run CX-7.cs
// CX-7: YEARFRAC basis 1 always divides by the average year length, also for periods of at most one year that cross a year boundary
#:package ClosedXML@0.105.1
#:property PublishAot=false
using ClosedXML.Excel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
string[] formulas = {
    @"YEARFRAC(DATE(2000,1,1),DATE(2001,1,1),1)",
    @"YEARFRAC(DATE(2023,12,31),DATE(2024,1,1),1)",
    @"YEARFRAC(DATE(2003,12,6),DATE(2004,3,5),1)"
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
