//go:build ignore

// EX-22: AVERAGE, VAR, STDEV, VARP, STDEVP (ranges) and MIN (single cell) count numeric text stored in referenced cells
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-22.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	f.SetCellStr("Sheet1", "B3", "7") // text cell
	f.SetCellFloat("Sheet1", "B4", 2, -1, 64)
	f.SetCellFloat("Sheet1", "B5", 3, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=AVERAGE(B3:B5)", "2.5"},
		{"=VAR(B3:B5)", "0.5"},
		{"=STDEV(B3:B5)", "0.707106781186548"},
		{"=VARP(B3:B5)", "0.25"},
		{"=MIN(B3)", "0"},
		{"=SUM(B3:B5)", "5 (control: SUM ignores the text)"},
		{"=COUNT(B3:B5)", "2 (control)"},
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
