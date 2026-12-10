//go:build ignore

// EX-25: TREND / GROWTH: a scalar new_x is ignored, and a 0 in known_x gives #NUM!
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-25.go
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
	f.SetCellFloat("Sheet1", "A3", 3, -1, 64)
	f.SetCellFloat("Sheet1", "C1", 1, -1, 64)
	f.SetCellFloat("Sheet1", "C2", 2, -1, 64)
	f.SetCellFloat("Sheet1", "C3", 3, -1, 64)
	f.SetCellFloat("Sheet1", "E1", 1, -1, 64)
	f.SetCellFloat("Sheet1", "E2", 2, -1, 64)
	f.SetCellFloat("Sheet1", "E3", 4, -1, 64)
	f.SetCellFloat("Sheet1", "F1", 0, -1, 64)
	f.SetCellFloat("Sheet1", "F2", 5, -1, 64)
	f.SetCellFloat("Sheet1", "F3", 2, -1, 64)
	f.SetCellFloat("Sheet1", "G1", 2, -1, 64)
	f.SetCellFloat("Sheet1", "G2", 4, -1, 64)
	f.SetCellFloat("Sheet1", "G3", 8, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=TREND(A1:A3,C1:C3,4)", "4"},
		{"=GROWTH(G1:G3,C1:C3,4)", "16"},
		{"=TREND(E1:E3,F1:F3)", "2.02631578947368 (fitted value at x=0)"},
		{"=GROWTH(E1:E3,F1:F3)", "1.54925964226666 (fitted value at x=0)"},
		{"=SLOPE(E1:E3,F1:F3)", "0.131578947368421 (control)"},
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
