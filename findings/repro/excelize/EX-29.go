//go:build ignore

// EX-29: Missing argument validation: NORM.DIST sd=0, WEIBULL x<0, PERMUT k<0, CODE(""), MIN("a") return numbers
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-29.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=NORM.DIST(1,0,0,TRUE)", "#NUM! (standard_dev <= 0)"},
		{"=WEIBULL(-1,3,4,FALSE)", "#NUM! (x < 0)"},
		{"=PERMUT(4,-2)", "#NUM! (number_chosen < 0)"},
		{"=CODE(\"\")", "#VALUE!"},
		{"=MIN(\"a\")", "#VALUE! (text argument that is not a number)"},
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
