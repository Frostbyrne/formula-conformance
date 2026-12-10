//go:build ignore

// EX-11: DATE does not add 1900 to years 0-1899 and does not reject years < 0 or > 9999
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-11.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=DATE(108,1,2)", "39449 (Microsoft: 2008-01-02)"},
		{"=DATE(1899,12,31)", "693962 (year 3799)"},
		{"=DATE(-1,1,1)", "#NUM!"},
		{"=DATE(10000,1,1)", "#NUM!"},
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
