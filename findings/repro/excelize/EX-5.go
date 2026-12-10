//go:build ignore

// EX-5: AMORLINC and AMORDEGRC reject date serial numbers (Microsoft's own examples return #VALUE!)
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-5.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	f.SetCellFloat("Sheet1", "B1", 39679, -1, 64)
	f.SetCellFloat("Sheet1", "B2", 39813, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=AMORLINC(2400,39679,39813,300,1,0.15,1)", "360 (Microsoft AMORLINC example)"},
		{"=AMORLINC(2400,B1,B2,300,1,0.15,1)", "360"},
		{"=AMORLINC(2400,DATE(2008,8,19),DATE(2008,12,31),300,1,0.15,1)", "360"},
		{"=AMORDEGRC(2400,39679,39813,300,1,0.15,1)", "776 (Microsoft AMORDEGRC example)"},
		{"=AMORLINC(2400,\"2008-08-19\",\"2008-12-31\",300,1,0.15,1)", "360 (control: text dates work)"},
	}
	for i, c := range cases {
		cell := fmt.Sprintf("Z%d", i+1)
		if err := f.SetCellFormula("Sheet1", cell, c.formula); err != nil {
			panic(err)
		}
		v, err := f.CalcCellValue("Sheet1", cell)
		fmt.Printf("%s -> %q (err: %v); expected %s\n", c.formula, v, err, c.expected)
	}
}
