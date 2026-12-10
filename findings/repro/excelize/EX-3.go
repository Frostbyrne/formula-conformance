//go:build ignore

// EX-3: HARMEAN returns #N/A for a range or array argument
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-3.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	f.SetCellFloat("Sheet1", "A1", 1, -1, 64)
	f.SetCellFloat("Sheet1", "A2", 2, -1, 64)
	f.SetCellFloat("Sheet1", "A3", 4, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=HARMEAN(A1:A3)", "1.71428571428571"},
		{"=HARMEAN({1,2,4})", "1.71428571428571"},
		{"=HARMEAN(1,2,4)", "1.71428571428571 (control)"},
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
