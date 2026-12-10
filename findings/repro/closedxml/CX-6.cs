// Install/run (fresh NuGet download of the latest release, ClosedXML 0.105.1, .NET 10 SDK):
//   dotnet run CX-6.cs
// CX-6: BINOM.DIST/BINOMDIST return #NUM! when COMBIN(n,k) overflows a double
#:package ClosedXML@0.105.1
#:property PublishAot=false
using ClosedXML.Excel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
string[] formulas = {
    @"BINOM.DIST(500,1030,0.5,FALSE)",
    @"BINOMDIST(500,1030,0.5,TRUE)",
    @"BINOM.DIST(500,1020,0.5,FALSE)"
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
