//go:build ignore

// EX-12: YEARFRAC returns a negative fraction when start_date is after end_date
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-12.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=YEARFRAC(DATE(2023,3,31),DATE(2023,1,30))", "0.166666666666667"},
		{"=YEARFRAC(DATE(2023,3,31),DATE(2023,1,30),1)", "0.164383561643836"},
		{"=YEARFRAC(DATE(2023,1,30),DATE(2023,3,31),1)", "0.164383561643836 (control)"},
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
