// JSON-lines harness for excelize (github.com/xuri/excelize/v2), see ../README.md.
//
// One process serves one engine configuration.  Every case gets a fresh
// workbook (excelize.NewFile, sheet "Sheet1"); cells are written with
// SetCellFloat / SetCellStr / SetCellBool, the formula goes into Sheet1!Z100 via
// SetCellFormula, and the result is read with
// File.CalcCellValue("Sheet1", "Z100", excelize.Options{RawCellValue: true}).
//
// CalcCellValue returns only a string, so the result *type* is recovered from
// the engine itself: a second cell Z101 holds =TYPE(Z100) (excelize resolves a
// reference to a formula cell to its typed internal value), giving
// 1 number, 2 text, 4 logical, 16 error, 64 array.  See README.md for the
// mapping rules and limitations.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"regexp"
	"runtime/debug"
	"strconv"
	"strings"
	"time"

	"github.com/xuri/excelize/v2"
)

const (
	sheet       = "Sheet1"
	formulaCell = "Z100"
	typeCell    = "Z101"
	caseTimeout = 20 * time.Second
)

var errorCodes = map[string]bool{
	"#NULL!": true, "#DIV/0!": true, "#VALUE!": true, "#REF!": true, "#NAME?": true,
	"#NUM!": true, "#N/A": true, "#GETTING_DATA": true, "#SPILL!": true, "#CALC!": true,
	"#CIRC!": true, "#ERROR!": true,
}

var notSupportRe = regexp.MustCompile(`^not support (\S+) function$`)

var implName string

func engineVersion() string {
	if bi, ok := debug.ReadBuildInfo(); ok {
		for _, d := range bi.Deps {
			if d.Path == "github.com/xuri/excelize/v2" {
				v := d.Version
				if d.Replace != nil {
					v += " => " + d.Replace.Version
				}
				return v
			}
		}
		return "unknown (" + bi.GoVersion + ")"
	}
	return "unknown"
}

type caseIn struct {
	Formula string                 `json:"formula"`
	Cells   map[string]interface{} `json:"cells"`
}

type request struct {
	Op    string   `json:"op"`
	Cases []caseIn `json:"cases"`
}

func num(v float64) interface{} {
	if math.IsNaN(v) || math.IsInf(v, 0) {
		return fmt.Sprintf("err:non-finite result %v", v)
	}
	if v == 0 {
		v = 0 // drop the sign of -0
	}
	return map[string]interface{}{"t": "n", "v": v}
}

func evalCase(c caseIn) (out interface{}) {
	defer func() {
		if r := recover(); r != nil {
			out = fmt.Sprintf("err:panic: %v", r)
			if s, ok := out.(string); ok && len(s) > 300 {
				out = s[:300]
			}
		}
	}()
	f := excelize.NewFile()
	defer f.Close()
	for ref, val := range c.Cells {
		var err error
		switch x := val.(type) {
		case bool:
			err = f.SetCellBool(sheet, ref, x)
		case float64:
			err = f.SetCellFloat(sheet, ref, x, -1, 64)
		case string:
			err = f.SetCellStr(sheet, ref, x)
		case nil:
			continue
		default:
			return fmt.Sprintf("err:unsupported cell value %v", val)
		}
		if err != nil {
			return "err:set cell " + ref + ": " + err.Error()
		}
	}
	if err := f.SetCellFormula(sheet, formulaCell, c.Formula); err != nil {
		return "err:SetCellFormula: " + err.Error()
	}
	if err := f.SetCellFormula(sheet, typeCell, "=TYPE("+formulaCell+")"); err != nil {
		return "err:SetCellFormula(type probe): " + err.Error()
	}
	res, err := f.CalcCellValue(sheet, formulaCell, excelize.Options{RawCellValue: true})
	if err != nil {
		msg := err.Error()
		if m := notSupportRe.FindStringSubmatch(msg); m != nil {
			// excelize's own outcome for a function it does not implement:
			// cell value #VALUE! with error "not support X function".  Not #NAME?,
			// so it is reported as a harness-level err (see README).
			return "err:not support " + m[1] + " function (excelize cell value " + res + ")"
		}
		if errorCodes[res] {
			return map[string]interface{}{"t": "e", "v": res}
		}
		if errorCodes[msg] {
			return map[string]interface{}{"t": "e", "v": msg}
		}
		return "err:CalcCellValue: " + truncate(msg, 200) + " (value " + strconv.Quote(truncate(res, 50)) + ")"
	}
	typ, terr := f.CalcCellValue(sheet, typeCell, excelize.Options{RawCellValue: true})
	if terr != nil {
		return "err:type probe: " + truncate(terr.Error(), 200)
	}
	return mapTyped(res, typ)
}

func mapTyped(res, typ string) interface{} {
	switch typ {
	case "16":
		if errorCodes[res] {
			return map[string]interface{}{"t": "e", "v": res}
		}
		return "err:TYPE says error but value is " + strconv.Quote(truncate(res, 80))
	case "4":
		switch strings.ToUpper(res) {
		case "TRUE":
			return map[string]interface{}{"t": "b", "v": true}
		case "FALSE":
			return map[string]interface{}{"t": "b", "v": false}
		}
		return "err:TYPE says logical but value is " + strconv.Quote(truncate(res, 80))
	case "2":
		return map[string]interface{}{"t": "s", "v": res}
	case "1":
		if res == "" {
			return num(0) // blank result
		}
		v, err := strconv.ParseFloat(res, 64)
		if err != nil {
			return "err:TYPE says number but value is " + strconv.Quote(truncate(res, 80))
		}
		return num(v)
	case "64":
		// array: CalcCellValue already reduced it to its top-left element
		return untyped(res)
	}
	return "err:unexpected TYPE probe result " + strconv.Quote(typ) + " for value " + strconv.Quote(truncate(res, 80))
}

// untyped infers the type from the string alone (array results only).
func untyped(res string) interface{} {
	if errorCodes[res] {
		return map[string]interface{}{"t": "e", "v": res}
	}
	if res == "TRUE" || res == "FALSE" {
		return map[string]interface{}{"t": "b", "v": res == "TRUE"}
	}
	if v, err := strconv.ParseFloat(res, 64); err == nil {
		return num(v)
	}
	return map[string]interface{}{"t": "s", "v": res}
}

func truncate(s string, n int) string {
	if len(s) > n {
		return s[:n]
	}
	return s
}

func evalWithTimeout(c caseIn) interface{} {
	ch := make(chan interface{}, 1)
	go func() { ch <- evalCase(c) }()
	select {
	case r := <-ch:
		return r
	case <-time.After(caseTimeout):
		// the goroutine cannot be killed; it is abandoned (see README)
		return fmt.Sprintf("err:timeout after %ds", int(caseTimeout.Seconds()))
	}
}

func main() {
	implName = "excelize " + engineVersion() + " (Go " + strings.TrimPrefix(goVersion(), "go") + ", CalcCellValue RawCellValue)"
	in := bufio.NewReaderSize(os.Stdin, 1<<20)
	w := bufio.NewWriter(os.Stdout)
	reply := func(obj interface{}) {
		b, err := json.Marshal(obj)
		if err != nil {
			b, _ = json.Marshal(map[string]string{"error": "marshal: " + err.Error()})
		}
		w.Write(b)
		w.WriteByte('\n')
		w.Flush()
	}
	for {
		line, err := in.ReadBytes('\n')
		if len(strings.TrimSpace(string(line))) > 0 {
			var req request
			if jerr := json.Unmarshal(line, &req); jerr != nil {
				reply(map[string]string{"error": "bad json: " + jerr.Error()})
			} else {
				switch req.Op {
				case "info":
					reply(map[string]string{"impl": implName, "dialect": "excel"})
				case "eval":
					res := make([]interface{}, 0, len(req.Cases))
					for _, c := range req.Cases {
						r := evalWithTimeout(c)
						if _, e := json.Marshal(r); e != nil {
							r = "err:unserialisable result: " + e.Error()
						}
						res = append(res, r)
					}
					reply(map[string]interface{}{"r": res})
				default:
					reply(map[string]string{"error": "unknown op " + strconv.Quote(req.Op)})
				}
			}
		}
		if err != nil {
			return
		}
	}
}

func goVersion() string {
	if bi, ok := debug.ReadBuildInfo(); ok {
		return bi.GoVersion
	}
	return "?"
}
