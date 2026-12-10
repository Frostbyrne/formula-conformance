//go:build ignore

// EX-8: GAMMALN overflows for x > 171.6 (+INF on v2.11.1; #NUM! on master) although GAMMALN.PRECISE is fine
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-8.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=GAMMALN(200)", "857.933669825857"},
		{"=GAMMALN(1000000)", "12815504.5691476"},
		{"=GAMMALN.PRECISE(200)", "857.933669825857 (control)"},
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
