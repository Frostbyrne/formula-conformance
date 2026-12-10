//go:build ignore

// EX-23: MAXA / MINA ignore text in referenced cells (Microsoft: text counts as 0)
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-23.go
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
	f.SetCellStr("Sheet1", "B7", "Hello") // text cell
	cases := []struct{ formula, expected string }{
		{"=MAXA(-1,B7)", "0"},
		{"=MINA(1,B7)", "0"},
		{"=MINA(B3:B5)", "0"},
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
