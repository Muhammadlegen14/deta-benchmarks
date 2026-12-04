# Dependencies and licences

This repository contains only original work under Apache-2.0. It does not bundle third-party code or CAD models.
Installing it downloads these packages from PyPI.

## Needed by the grader

| Package | Purpose | Licence |
| --- | --- | --- |
| `cadquery-ocp` | Python bindings for Open CASCADE Technology | Apache-2.0 (bindings) |
| Open CASCADE Technology | CAD kernel, shipped inside `cadquery-ocp` | LGPL-2.1 with the OCCT exception |
| `vtk` | Required by `cadquery-ocp`; not used directly | BSD-3-Clause |
| `numpy` | Arithmetic | BSD-3-Clause and other permissive licences |
| `jsonschema` | Validation of case files | MIT |

## Needed only to build the reference models and run the tests

| Package | Purpose | Licence |
| --- | --- | --- |
| `cadquery` | Parametric modelling | Apache-2.0 |
| `casadi` | Required by `cadquery`; not used directly | LGPL-3.0 or later |
| `nlopt` | Required by `cadquery`; not used directly | MIT, with parts that make the compiled library LGPL |
| `pytest`, `ruff` | Tests and style | MIT |

The binary wheels of `cadquery-ocp` and `vtk` contain further libraries, for example for image formats, under their own
terms. Most other indirect dependencies use permissive licences (MIT, BSD, Apache-2.0, PSF, MIT-CMU). The LGPL
components are separate libraries that are installed unmodified and loaded dynamically, so they do not change the
licence of this repository. Anyone who redistributes them, for example in a container image, must follow their terms.

This page was reviewed for version 0.1.0 and is a summary, not legal advice. CI checks the packages needed by the grader
against a database of known vulnerabilities.