//go:build ignore

// EX-14: DOLLARDE / DOLLARFR are wrong for negative prices
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-14.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=DOLLARDE(-1.1,10)", "-1.1"},
		{"=DOLLARDE(-1.02,16)", "-1.125"},
		{"=DOLLARFR(-1.125,16)", "-1.02"},
		{"=DOLLARDE(1.02,16)", "1.125 (control)"},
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
