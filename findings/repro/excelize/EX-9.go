//go:build ignore

// EX-9: NORM.S.DIST / NORMSDIST / NORM.DIST lower tail underflows to 0 below z = -8.3 and is 1.8% off at z = -8
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-9.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=NORM.S.DIST(-10,TRUE)", "7.61985302416053E-24"},
		{"=NORMSDIST(-8)", "6.22096057427178E-16"},
		{"=NORM.DIST(-3,2,0.5,TRUE)", "7.61985302416053E-24"},
		{"=1-NORM.S.DIST(10,TRUE)", "0 (control; upper tail cannot resolve it)"},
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
