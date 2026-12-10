// Install/run (fresh NuGet download of the latest release, ClosedXML 0.105.1, .NET 10 SDK):
//   dotnet run CX-11.cs
// CX-11: DATEVALUE/TIMEVALUE reject date-time text that has seconds or an ISO date
#:package ClosedXML@0.105.1
#:property PublishAot=false
using ClosedXML.Excel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
string[] formulas = {
    @"DATEVALUE(""3/5/2024 13:45"")",
    @"DATEVALUE(""3/5/2024 13:45:00"")",
    @"DATEVALUE(""2024-03-05 13:45:00"")",
    @"TIMEVALUE(""3/5/2024 13:45"")",
    @"TIMEVALUE(""3/5/2024 6:05:07"")",
    @"TIMEVALUE(""1999-11-22 06:05:07"")"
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
