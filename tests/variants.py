"""Different files that all describe the same correct part, as other CAD systems might write it."""

import math

import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_NurbsConvert
from OCP.ShapeFix import ShapeFix_Shape
from OCP.ShapeUpgrade import ShapeUpgrade_ShapeDivideAngle

from deta_benchmarks.checks import axis_rotations
from deta_benchmarks.geometry import Model, read_step
from deta_benchmarks.stepio import write_step


def moved(shape, folder):
    """Turned to another axis-aligned orientation, far from the origin."""
    return Model(shape).posed(axis_rotations()[17], np.array([137.3, -41.2, 800.05])).shape


def split_faces(shape, folder):
    """Round faces cut into quarter turns, as many modellers do."""
    divide = ShapeUpgrade_ShapeDivideAngle(math.pi / 2, shape)
    divide.Perform()
    fix = ShapeFix_Shape(divide.Result())
    fix.Perform()
    return fix.Shape()


def free_form(shape, folder):
    """Every surface stored as a NURBS surface instead of a plane, cylinder or cone."""
    return BRepBuilderAPI_NurbsConvert(shape, True).Shape()


def inch_file(shape, folder):
    """Written as an AP242 STEP file in inches and read back."""
    path = folder / "inch.step"
    write_step(shape, path, schema="AP242DIS", unit="INCH")
    return read_step(path)


EQUIVALENT = {f.__name__: f for f in (moved, split_faces, free_form, inch_file)}
