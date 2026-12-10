//go:build ignore

// EX-4: TRUNC overflows its int conversion for abs(x) >= 2^63 (returns -9.22E+18 on amd64)
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-4.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=TRUNC(1E+20)", "1E+20"},
		{"=TRUNC(1E+20,0)", "1E+20"},
		{"=TRUNC(-1E+19)", "-1E+19"},
		{"=INT(1E+20)", "1E+20 (control)"},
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
