"""Shared helpers for oracle generators."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "cases")

# Tolerance policy (see docs/TOLERANCES.md)
TOL_EXACT = {"rel": 1e-12, "abs": 0.0}
TOL_ITER = {"rel": 1e-9, "abs": 0.0}       # RATE / IRR / XIRR (iterative)
TOL_INT = {"rel": 0.0, "abs": 0.0}         # integers / serials / exact decimals


def num(v):
    return {"t": "n", "v": float(v)}


def s(v):
    return {"t": "s", "v": v}


def b(v):
    return {"t": "b", "v": bool(v)}


def e(code):
    return {"t": "e", "v": code}


class Writer:
    def __init__(self, path, prefix):
        self.path = os.path.join(CASES, path)
        self.prefix = prefix
        self.rows = []

    def add(self, family, function, formula, expected, *, basis, citation,
            tol=None, cells=None, method=None, note=None, contested=None,
            alt=None, crosscheck=None):
        row = {
            "id": f"{self.prefix}.{family}.{len(self.rows)+1:04d}",
            "family": family,
            "function": function,
            "formula": formula,
            "cells": cells or {},
            "expected": expected,
            "tol": tol if tol is not None else (TOL_EXACT if expected["t"] == "n" else TOL_INT),
            "basis": basis,
            "citation": citation,
        }
        if method: row["method"] = method
        if note: row["note"] = note
        if contested: row["contested"] = contested     # str reason
        if alt: row["alt"] = alt                         # list of {basis, expected, why}
        if crosscheck: row["crosscheck"] = crosscheck
        self.rows.append(row)
        return row

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            for r in self.rows:
                line = json.dumps(r, ensure_ascii=False)
                try:
                    line.encode("utf-8")
                except UnicodeEncodeError:  # lone surrogates (UTF-16 alternatives): escape
                    line = json.dumps(r, ensure_ascii=True)
                f.write(line + "\n")
        return len(self.rows)
