//go:build ignore

// EX-21: NETWORKDAYS / NETWORKDAYS.INTL subtract a holiday twice when it is listed twice
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-21.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	f.SetCellFloat("Sheet1", "H1", 45306, -1, 64)
	f.SetCellFloat("Sheet1", "H2", 45306, -1, 64)
	cases := []struct{ formula, expected string }{
		{"=NETWORKDAYS(DATE(2024,1,1),DATE(2024,1,31),H1:H2)", "22"},
		{"=NETWORKDAYS.INTL(DATE(2024,1,1),DATE(2024,1,31),1,H1:H2)", "22"},
		{"=NETWORKDAYS(DATE(2024,1,1),DATE(2024,1,31),H1)", "22 (control)"},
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
