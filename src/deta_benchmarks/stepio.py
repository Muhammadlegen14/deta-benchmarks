"""STEP writing with clean metadata, header inspection, and interoperability round trips."""

from __future__ import annotations

import re
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from OCP.APIHeaderSection import APIHeaderSection_MakeHeader
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.StepBasic import StepBasic_Product
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
from OCP.TCollection import TCollection_HAsciiString
from OCP.TopoDS import TopoDS_Shape

from .geometry import Model, read_step

STEP_SCHEMAS = ("AP203", "AP214IS", "AP242DIS")


def write_step(
    shape: TopoDS_Shape,
    path: str | Path,
    name: str = "part",
    schema: str = "AP214IS",
    unit: str = "MM",
) -> None:
    """Write a STEP file whose header names no person, machine, path or time of day."""
    if schema not in STEP_SCHEMAS:
        raise ValueError(f"unknown STEP schema {schema}")
    writer = STEPControl_Writer()  # must exist before its static parameters can be set
    Interface_Static.SetCVal_s("write.step.schema", schema)
    Interface_Static.SetCVal_s("write.step.unit", unit)
    Interface_Static.SetCVal_s("write.step.product.name", name)
    # The schema is read when the model is created, so start a new one with it in force.
    writer.Model(True)
    try:
        if writer.Transfer(shape, STEPControl_AsIs) != IFSelect_RetDone:
            raise RuntimeError("the shape could not be translated to STEP")
        text = TCollection_HAsciiString
        model = writer.Model()
        for number in range(1, model.NbEntities() + 1):
            entity = model.Value(number)
            if isinstance(entity, StepBasic_Product):  # drop the per-session counter in the name
                entity.SetName(text(name))
                entity.SetId(text(name))
        header = APIHeaderSection_MakeHeader(model)
        header.SetName(text(name))
        header.SetTimeStamp(text("2000-01-01T00:00:00"))
        header.SetAuthorValue(1, text(""))
        header.SetOrganizationValue(1, text("DETA Benchmarks"))
        header.SetOriginatingSystem(text("deta-benchmarks"))
        header.SetAuthorisation(text(""))
        if writer.Write(str(path)) != IFSelect_RetDone:
            raise RuntimeError("the STEP file could not be written")
    finally:
        Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
        Interface_Static.SetCVal_s("write.step.unit", "MM")


def read_header(path: str | Path) -> dict:
    """Header fields that identify people and tools, read as text without a CAD kernel."""
    with open(path, encoding="latin-1") as handle:
        head = handle.read(20000).split("ENDSEC;")[0]
    compact = re.sub(r"\s+", " ", head)
    name = re.search(r"FILE_NAME\s*\((.*?)\)\s*;", compact)
    schema = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'(.*?)'", compact)
    strings = re.findall(r"'((?:[^']|'')*)'", name.group(1)) if name else []
    return {"file_name_strings": strings, "schema": schema.group(1) if schema else None}


@dataclass
class RoundTrip:
    route: str
    passed: bool
    solids: int
    volume_error: float
    area_error: float
    size_error_mm: float
    valid: bool
    message: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _compare(route: str, before: Model, after: Model) -> RoundTrip:
    volume_error = abs(after.volume / before.volume - 1)
    area_error = abs(after.surface_area / before.surface_area - 1)
    size = [m.bounds[1] - m.bounds[0] for m in (before, after)]
    size_error = float(np.abs(size[0] - size[1]).max())
    problems = []
    if len(after.solids) != len(before.solids):
        problems.append(f"{len(before.solids)} solid(s) became {len(after.solids)}")
    if not after.is_valid:
        problems.append("invalid after the round trip")
    if volume_error > 1e-5:
        problems.append("volume changed")
    if area_error > 1e-5:
        problems.append("surface area changed")
    if size_error > 1e-3:
        problems.append("overall size changed")
    return RoundTrip(
        route=route,
        passed=not problems,
        solids=len(after.solids),
        volume_error=float(volume_error),
        area_error=float(area_error),
        size_error_mm=size_error,
        valid=after.is_valid,
        message="; ".join(problems),
    )


def round_trips(shape: TopoDS_Shape) -> list[RoundTrip]:
    """Write and re-read a shape through each supported exchange route."""
    before = Model(shape)
    results = []
    routes = [(schema, "MM") for schema in STEP_SCHEMAS] + [("AP214IS", "INCH")]
    with tempfile.TemporaryDirectory() as folder:
        for schema, unit in routes:
            path = Path(folder) / f"{schema}-{unit}.step"
            write_step(shape, path, schema=schema, unit=unit)
            results.append(_compare(f"STEP {schema} ({unit.lower()})", before, Model(read_step(path))))
        path = Path(folder) / "part.brep"
        BRepTools.Write_s(shape, str(path))
        restored = TopoDS_Shape()
        BRepTools.Read_s(restored, str(path), BRep_Builder())
        results.append(_compare("OCCT BREP", before, Model(restored)))
    return results
