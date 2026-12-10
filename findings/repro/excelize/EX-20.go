//go:build ignore

// EX-20: WEEKNUM with return_type 21 (ISO 8601) disagrees with ISOWEEKNUM at year boundaries
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-20.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=WEEKNUM(DATE(2024,12,30),21)", "1"},
		{"=WEEKNUM(DATE(2027,1,1),21)", "53"},
		{"=ISOWEEKNUM(DATE(2024,12,30))", "1 (control)"},
		{"=ISOWEEKNUM(DATE(2027,1,1))", "53 (control)"},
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
