// Install/run (fresh NuGet download of the latest release, ClosedXML 0.105.1, .NET 10 SDK):
//   dotnet run CX-1.cs
// CX-1: TEXT() returns #VALUE! for every positive number >= 2958466 whatever the format (operator-precedence slip in the date-limit check)
#:package ClosedXML@0.105.1
#:property PublishAot=false
using ClosedXML.Excel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
string[] formulas = {
    @"TEXT(2958465,""0"")",
    @"TEXT(2958466,""0"")",
    @"TEXT(3000000,""#,##0.00"")",
    @"TEXT(1E+20,""0"")",
    @"TEXT(-3000000,""0"")"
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
