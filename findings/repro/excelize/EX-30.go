//go:build ignore

// EX-30: TBILLPRICE / TBILLEQ / TBILLYIELD reject a bill of exactly one year when that year has 366 days
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-30.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=TBILLPRICE(DATE(1996,1,1),DATE(1997,1,1),5%)", "94.9166666666667"},
		{"=TBILLYIELD(DATE(1996,1,1),DATE(1997,1,1),94.92)", "0.0526413960332428"},
		{"=TBILLPRICE(DATE(1997,1,1),DATE(1998,1,1),5%)", "94.9305555555556 (control: 365-day year)"},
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
