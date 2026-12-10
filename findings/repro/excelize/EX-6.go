//go:build ignore

// EX-6: CHISQ.INV.RT / CHIINV return 5*df whenever the true quantile is above 5*df
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-6.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=CHIINV(0.01,1)", "6.63489660102121 (the 1% critical value for 1 df)"},
		{"=CHISQ.INV.RT(0.5,100)", "99.3341292359885"},
		{"=CHIINV(0.5,50)", "49.3349367339768"},
		{"=CHISQ.INV.RT(1E-10,3)", "49.5421559275237"},
		{"=CHISQ.INV(0.5,100)", "99.3341292359885 (control: left-tail inverse is right)"},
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
