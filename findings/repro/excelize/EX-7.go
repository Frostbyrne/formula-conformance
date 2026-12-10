//go:build ignore

// EX-7: BINOM.DIST / BINOMDIST overflow for n > 170 (factorials): +INF at n=171, #NUM! at n=1000
//
// Install (fresh module, latest release):
//   go mod init exrepro && go get github.com/xuri/excelize/v2@v2.11.1
// Run:
//   go run EX-7.go
package main

import (
	"fmt"

	"github.com/xuri/excelize/v2"
)

func main() {
	f := excelize.NewFile()
	defer f.Close()
	cases := []struct{ formula, expected string }{
		{"=BINOM.DIST(1,1000,0.001,FALSE)", "0.368063488259223"},
		{"=BINOMDIST(500,1030,0.5,TRUE)", "0.183105608899959"},
		{"=BINOM.DIST(1,171,0.5,FALSE)", "5.71303456782207E-50"},
		{"=BINOM.DIST(1,170,0.5,FALSE)", "1.13592500178918E-49 (control)"},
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
