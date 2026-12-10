//go:build ignore

// EX-2: NPV discounts only the first cell of a range or array argument
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-2.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	f.SetCellFloat("Sheet1", "A1", 4, -1, 64)
	f.SetCellFloat("Sheet1", "A2", 5, -1, 64)
	f.SetCellFloat("Sheet1", "A3", 7, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=NPV(0.1,A1:A3)", "13.0277986476334"},
		{"=NPV(0.1,A1,A2,A3)", "13.0277986476334 (control)"},
		{"=NPV(0.1,{4,5,7})", "13.0277986476334"},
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
