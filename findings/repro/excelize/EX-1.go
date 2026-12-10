//go:build ignore

// EX-1: Negative numbers inside array constants: the minus sign is dropped or the formula is rejected
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-1.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	f.SetCellFloat("Sheet1", "A1", 100, -1, 64)
	f.SetCellFloat("Sheet1", "A2", 200, -1, 64)
	f.SetCellFloat("Sheet1", "A3", -50, -1, 64)
	f.SetCellFloat("Sheet1", "A4", 300, -1, 64)
	f.SetCellFloat("Sheet1", "A5", -200, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=SUM({1,-2,3})", "2"},
		{"=AVERAGE({10,-20,30})", "6.66666666666667"},
		{"=MIRR({100,200,-50,300,-200},5%,6%)", "0.342823387842177 (same cash flows from cells give this)"},
		{"=MIRR(A1:A5,5%,6%)", "0.342823387842177 (control: same data from a range)"},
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
