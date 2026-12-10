// Install/run (fresh NuGet download of the latest release, ClosedXML 0.105.1, .NET 10 SDK):
//   dotnet run CX-2.cs
// CX-2: SEARCH with a '*' wildcard fails unless the match runs to the end of the text
#:package ClosedXML@0.105.1
#:property PublishAot=false
using ClosedXML.Excel;
using System.Globalization;

CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("en-US");
string[] formulas = {
    @"SEARCH(""a*c"",""abc"")",
    @"SEARCH(""a*c"",""abcd"")",
    @"SEARCH(""p*t"",""Profit Margin"")"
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
