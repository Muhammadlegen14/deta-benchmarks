"""Measurements on boundary-representation solids.

Everything here reads a shape and returns plain numbers. Nothing here knows about
benchmark cases or tolerances; that lives in :mod:`deta_benchmarks.checks`.

Units are millimetres throughout. STEP files in other units are converted on import.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeVertex
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepIntCurveSurface import BRepIntCurveSurface_Inter
from OCP.BRepTools import BRepTools
from OCP.BRepTopAdaptor import BRepTopAdaptor_FClass2d
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane
from OCP.gp import gp_Ax3, gp_Cone, gp_Cylinder, gp_Dir, gp_Lin, gp_Pln, gp_Pnt, gp_Pnt2d, gp_Trsf, gp_Vec
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.Message import Message, Message_Gravity
from OCP.ShapeAnalysis import ShapeAnalysis_CanonicalRecognition
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_IN, TopAbs_OUT, TopAbs_REVERSED, TopAbs_SHELL, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Compound, TopoDS_Shape

#: Largest deviation (mm) allowed when a free-form face is recognised as a cylinder or cone.
RECOGNITION_TOLERANCE = 1e-3
#: Radius / axis agreement (mm) required to treat two faces as parts of one feature.
MERGE_TOLERANCE = 2e-3
#: Requested relative accuracy of volume and area integration. The kernel's default
#: fixed-order rule is up to 1% wrong on free-form (NURBS) versions of round faces.
INTEGRATION_ACCURACY = 1e-8
#: Number of angular bins used to measure how much of a full turn a feature covers.
ANGLE_BINS = 72
#: Sample points per edge (as intervals) and per face direction when two boundaries are compared.
EDGE_INTERVALS = 4
FACE_GRID = 4
#: Distances (mm) above this are confirmed with lines through the point in these directions.
PROXIMITY = 1e-4
PROBE_DIRECTIONS = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0.3, 0.2), (-0.2, 1, 0.3), (0.3, -0.2, 1))


def _silence_kernel() -> None:
    """Stop the kernel writing progress text to standard output, which belongs to our results."""
    for printer in Message.DefaultMessenger_s().Printers():
        printer.SetTraceLevel(Message_Gravity.Message_Fail)


_silence_kernel()


class StepReadError(ValueError):
    """The file could not be read as a STEP model."""


def read_step(path: str | Path) -> TopoDS_Shape:
    """Read a STEP file into one shape, converted to millimetres."""
    reader = STEPControl_Reader()
    Interface_Static.SetCVal_s("xstep.cascade.unit", "MM")
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        raise StepReadError("not a readable STEP file")
    reader.TransferRoots()
    if reader.NbShapes() == 0:
        raise StepReadError("the STEP file contains no shapes")
    return reader.OneShape()


def subshapes(shape: TopoDS_Shape, kind, avoid=None) -> list[TopoDS_Shape]:
    explorer = TopExp_Explorer(shape, kind) if avoid is None else TopExp_Explorer(shape, kind, avoid)
    found = []
    while explorer.More():
        found.append(explorer.Current())
        explorer.Next()
    return found


def rigid_transform(rotation: np.ndarray, translation: np.ndarray) -> gp_Trsf:
    trsf = gp_Trsf()
    r, t = np.asarray(rotation, float), np.asarray(translation, float)
    trsf.SetValues(
        r[0, 0], r[0, 1], r[0, 2], t[0],
        r[1, 0], r[1, 1], r[1, 2], t[1],
        r[2, 0], r[2, 1], r[2, 2], t[2],
    )  # fmt: skip
    return trsf


@dataclass(frozen=True)
class Round:
    """A cylindrical or conical feature, merged from one or more faces.

    ``start`` and ``end`` are the points on the axis at the extreme ends of the feature,
    ``d_start`` and ``d_end`` the diameters there (equal for a cylinder), and ``coverage``
    the fraction of a full turn that material surface exists for.
    """

    kind: str  # "hole" (material outside) or "boss" (material inside)
    start: tuple[float, float, float]
    end: tuple[float, float, float]
    d_start: float
    d_end: float
    coverage: float


@dataclass
class _Patch:
    kind: str
    axis: np.ndarray
    origin: np.ndarray  # point on the axis closest to the world origin
    lo: float
    hi: float
    r_lo: float
    r_hi: float
    bins: np.ndarray

    @property
    def slope(self) -> float:
        return (self.r_hi - self.r_lo) / (self.hi - self.lo)

    @property
    def r_zero(self) -> float:
        """Radius extrapolated to axial coordinate zero."""
        return self.r_lo - self.slope * self.lo


def _vec(p) -> np.ndarray:
    return np.array([p.X(), p.Y(), p.Z()])


def _canonical_axis(direction: np.ndarray) -> np.ndarray:
    """Give an undirected axis one repeatable sign."""
    d = direction / np.linalg.norm(direction)
    # Some component of a unit vector is at least 0.577. Using the first large one, rather than the
    # first that is not zero, keeps nearly parallel axes from getting opposite signs.
    return d if next(c for c in d if abs(c) > 0.5) > 0 else -d


def _recognise(face, surface):
    """Return ('cylinder'|'cone', gp axis) or None, recognising free-form equivalents."""
    kind = surface.GetType()
    if kind == GeomAbs_Cylinder:
        return "cylinder", surface.Cylinder().Axis()
    if kind == GeomAbs_Cone:
        return "cone", surface.Cone().Axis()
    if kind == GeomAbs_Plane:
        return None
    recognition = ShapeAnalysis_CanonicalRecognition(face)
    cylinder = gp_Cylinder(gp_Ax3(), 1.0)
    if recognition.IsCylinder(RECOGNITION_TOLERANCE, cylinder):
        return "cylinder", cylinder.Axis()
    cone = gp_Cone(gp_Ax3(), 0.5, 1.0)
    if recognition.IsCone(RECOGNITION_TOLERANCE, cone):
        return "cone", cone.Axis()
    return None


def _axial_extent(face, origin: np.ndarray, axis: np.ndarray) -> tuple[float, float]:
    """Exact extent of a face along an axis, measured from ``origin``."""
    frame = gp_Trsf()
    frame.SetTransformation(gp_Ax3(gp_Pnt(*origin), gp_Dir(*axis)))
    lo, hi = bounding_box(face.Moved(TopLoc_Location(frame)))
    return float(lo[2]), float(hi[2])


def _patch(face) -> _Patch | None:
    face = TopoDS.Face_s(face)
    surface = BRepAdaptor_Surface(face)
    recognised = _recognise(face, surface)
    if recognised is None:
        return None
    _, gp_axis = recognised
    axis = _canonical_axis(_vec(gp_axis.Direction()))
    location = _vec(gp_axis.Location())
    origin = location - axis * float(location @ axis)

    helper = np.array([1.0, 0, 0]) if abs(axis[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(axis, helper)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)

    u0, u1, v0, v1 = BRepTools.UVBounds_s(face)
    classifier = BRepTopAdaptor_FClass2d(face, 1e-7)
    flip = -1.0 if face.Orientation() == TopAbs_REVERSED else 1.0
    bins = np.zeros(ANGLE_BINS, bool)
    axial, radii, facing = [], [], []
    # An asymmetric grid: one parameter is angular, but which one depends on the surface type.
    for nu, nv in ((2 * ANGLE_BINS, 7), (7, 2 * ANGLE_BINS)):
        for i in range(nu):
            u = u0 + (u1 - u0) * (i + 0.5) / nu
            for j in range(nv):
                v = v0 + (v1 - v0) * (j + 0.5) / nv
                if classifier.Perform(gp_Pnt2d(u, v)) != TopAbs_IN:
                    continue
                point, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
                surface.D1(u, v, point, du, dv)
                relative = _vec(point) - origin
                along = float(relative @ axis)
                radial = relative - axis * along
                radius = float(np.linalg.norm(radial))
                if radius < 1e-9:
                    continue
                angle = math.atan2(float(radial @ e2), float(radial @ e1))
                bins[int((angle / (2 * math.pi) % 1.0) * ANGLE_BINS) % ANGLE_BINS] = True
                axial.append(along)
                radii.append(radius)
                facing.append(flip * float(np.cross(_vec(du), _vec(dv)) @ radial))
        if surface.GetType() in (GeomAbs_Cylinder, GeomAbs_Cone):
            break  # u is known to be the angle
    if not radii:
        return None
    lo, hi = _axial_extent(face, origin, axis)
    if hi - lo < 1e-6:
        return None
    if np.ptp(axial) > 1e-9:
        slope, intercept = np.polyfit(axial, radii, 1)
    else:
        slope, intercept = 0.0, float(np.mean(radii))
    if abs(slope) < 1e-6:
        slope, intercept = 0.0, float(np.mean(radii))
    return _Patch(
        kind="hole" if float(np.sum(facing)) < 0 else "boss",
        axis=axis,
        origin=origin,
        lo=lo,
        hi=hi,
        r_lo=float(slope * lo + intercept),
        r_hi=float(slope * hi + intercept),
        bins=bins,
    )


def _same_surface(a: _Patch, b: _Patch) -> bool:
    return (
        a.kind == b.kind
        and float(a.axis @ b.axis) > 1 - 1e-8
        and float(np.linalg.norm(a.origin - b.origin)) < MERGE_TOLERANCE
        and abs(a.slope - b.slope) < 1e-4
        and abs(a.r_zero - b.r_zero) < MERGE_TOLERANCE + 1e-4 * max(abs(a.lo), abs(a.hi))
    )


def bounding_box(shape: TopoDS_Shape) -> tuple[np.ndarray, np.ndarray]:
    """Tight axis-aligned bounds computed from exact geometry, not a mesh."""
    box = Bnd_Box()
    box.SetGap(0.0)
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    if box.IsVoid():
        raise ValueError("the shape is empty")
    values = box.Get()
    return np.array(values[:3]), np.array(values[3:])


def volume(shape: TopoDS_Shape) -> float:
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props, INTEGRATION_ACCURACY, False, False)
    return props.Mass()


def area(shape: TopoDS_Shape) -> float:
    props = GProp_GProps()
    BRepGProp.SurfaceProperties_s(shape, props, INTEGRATION_ACCURACY, False)
    return props.Mass()


class Boundary:
    """The faces of a shape, and points spread over all of its edges and faces."""

    def __init__(self, shape: TopoDS_Shape):
        builder, self.skin = BRep_Builder(), TopoDS_Compound()
        builder.MakeCompound(self.skin)
        for face in subshapes(shape, TopAbs_FACE):
            builder.Add(self.skin, face)
        points = [p for edge in subshapes(shape, TopAbs_EDGE) for p in self._edge_points(TopoDS.Edge_s(edge))]
        points += [p for face in subshapes(shape, TopAbs_FACE) for p in self._face_points(TopoDS.Face_s(face))]
        self.points = np.unique(np.round(points, 7), axis=0)

    @staticmethod
    def _edge_points(edge):
        if BRep_Tool.Degenerated_s(edge):
            return
        curve = BRepAdaptor_Curve(edge)
        first, last = curve.FirstParameter(), curve.LastParameter()
        for i in range(EDGE_INTERVALS + 1):
            yield _vec(curve.Value(first + (last - first) * i / EDGE_INTERVALS))

    @staticmethod
    def _face_points(face):
        surface, classifier = BRepAdaptor_Surface(face), BRepTopAdaptor_FClass2d(face, 1e-7)
        u0, u1, v0, v1 = BRepTools.UVBounds_s(face)
        for i in range(FACE_GRID):
            for j in range(FACE_GRID):
                u, v = u0 + (u1 - u0) * (i + 0.5) / FACE_GRID, v0 + (v1 - v0) * (j + 0.5) / FACE_GRID
                if classifier.Perform(gp_Pnt2d(u, v)) == TopAbs_IN:
                    yield _vec(surface.Value(u, v))

    def farthest_from(self, other: Boundary) -> tuple[float, np.ndarray]:
        """The sample point of this boundary that lies farthest from the faces of another one."""
        distance = BRepExtrema_DistShapeShape()
        distance.LoadS2(other.skin)
        worst, where = 0.0, self.points[0]
        for point in self.points:
            distance.LoadS1(BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float, point))).Vertex())
            if not distance.Perform():
                raise RuntimeError("distance could not be computed")
            value = float(distance.Value())
            if value > max(worst, PROXIMITY):
                value = min(value, other.upper_bound(point))
            if value > worst:
                worst, where = value, point
        return worst, where

    def upper_bound(self, point: np.ndarray) -> float:
        """A distance from ``point`` at which this boundary certainly has surface.

        The kernel's closest-point search can miss a face when the closest point lies on the seam of its
        periodic surface, and then reports a distance that is too large. Any place where a line through
        the point meets a face is a point of the boundary, so it corrects such results and can never
        make a real deviation look smaller than it is.
        """
        best = math.inf
        for direction in PROBE_DIRECTIONS:
            crossing = BRepIntCurveSurface_Inter()
            crossing.Init(self.skin, gp_Lin(gp_Pnt(*map(float, point)), gp_Dir(*direction)), 1e-7)
            while crossing.More():
                best = min(best, abs(crossing.W()))
                crossing.Next()
            if best < PROXIMITY:
                break
        return best


class Model:
    """A shape in a fixed pose, with lazily computed measurements."""

    def __init__(self, shape: TopoDS_Shape):
        self.shape = shape

    @classmethod
    def from_step(cls, path: str | Path) -> Model:
        return cls(read_step(path))

    def posed(self, rotation: np.ndarray, translation: np.ndarray) -> Model:
        return Model(self.shape.Moved(TopLoc_Location(rigid_transform(rotation, translation))))

    @cached_property
    def solids(self) -> list[TopoDS_Shape]:
        return sorted(subshapes(self.shape, TopAbs_SOLID), key=volume, reverse=True)

    @cached_property
    def stray_count(self) -> int:
        """Faces and edges that do not belong to a solid."""
        return len(subshapes(self.shape, TopAbs_FACE, TopAbs_SOLID)) + len(
            subshapes(self.shape, TopAbs_EDGE, TopAbs_FACE)
        )

    @cached_property
    def is_valid(self) -> bool:
        return bool(BRepCheck_Analyzer(self.shape, True).IsValid())

    @cached_property
    def is_closed(self) -> bool:
        shells = subshapes(self.shape, TopAbs_SHELL)
        return bool(shells) and all(BRep_Tool.IsClosed_s(shell) for shell in shells)

    @cached_property
    def bounds(self) -> tuple[np.ndarray, np.ndarray]:
        return bounding_box(self.shape)

    @cached_property
    def volume(self) -> float:
        return sum(volume(solid) for solid in self.solids)

    @cached_property
    def surface_area(self) -> float:
        return area(self.shape)

    @cached_property
    def face_count(self) -> int:
        return len(subshapes(self.shape, TopAbs_FACE))

    @cached_property
    def boundary(self) -> Boundary:
        return Boundary(self.shape)

    @cached_property
    def rounds(self) -> list[Round]:
        """All cylindrical and conical features, with split faces merged back together."""
        result = []
        for solid in self.solids:
            result.extend(self._rounds_of(solid))
        return result

    @staticmethod
    def _rounds_of(solid) -> list[Round]:
        groups: list[list[_Patch]] = []
        for face in subshapes(solid, TopAbs_FACE):
            patch = _patch(face)
            if patch is None:
                continue
            for group in groups:
                if _same_surface(group[0], patch):
                    group.append(patch)
                    break
            else:
                groups.append([patch])
        result = []
        for group in groups:
            group.sort(key=lambda p: p.lo)
            # Pieces that touch along the axis are one feature; a gap separates features,
            # for example the two lugs of a clevis that share a pin bore.
            runs: list[list[_Patch]] = [[group[0]]]
            for patch in group[1:]:
                if patch.lo <= max(p.hi for p in runs[-1]) + MERGE_TOLERANCE:
                    runs[-1].append(patch)
                else:
                    runs.append([patch])
            for run in runs:
                low = min(run, key=lambda p: p.lo)
                high = max(run, key=lambda p: p.hi)
                bins = np.logical_or.reduce([p.bins for p in run])
                result.append(
                    Round(
                        kind=low.kind,
                        start=tuple(low.origin + low.axis * low.lo),
                        end=tuple(low.origin + low.axis * high.hi),
                        d_start=2 * low.r_lo,
                        d_end=2 * high.r_hi,
                        coverage=float(bins.mean()),
                    )
                )
        return result

    def contains(self, point) -> bool | None:
        """True inside material, False outside, None when the point lies on the surface."""
        on_boundary = False
        for solid in self.solids:
            state = BRepClass3d_SolidClassifier(solid, gp_Pnt(*map(float, point)), 1e-6).State()
            if state == TopAbs_IN:
                return True
            if state != TopAbs_OUT:
                on_boundary = True
        return None if on_boundary else False

    def material_along(self, origin, direction) -> list[tuple[float, float]]:
        """Intervals of material along an infinite line, as distances from ``origin``."""
        origin, direction = np.asarray(origin, float), np.asarray(direction, float)
        if not np.linalg.norm(direction) > 0:
            raise ValueError("the line has no direction")
        unit = direction / np.linalg.norm(direction)
        line = gp_Lin(gp_Pnt(*origin), gp_Dir(*unit))
        hits = []
        crossing = BRepIntCurveSurface_Inter()
        crossing.Init(self.shape, line, 1e-7)
        while crossing.More():
            hits.append(crossing.W())
            crossing.Next()
        hits.sort()
        distinct: list[float] = []
        for hit in hits:
            if not distinct or hit - distinct[-1] > 1e-6:
                distinct.append(hit)
        intervals: list[tuple[float, float]] = []
        for a, b in zip(distinct, distinct[1:]):
            if self.contains(origin + unit * (a + b) / 2) is not True:
                continue
            if intervals and abs(intervals[-1][1] - a) < 1e-9:
                intervals[-1] = (intervals[-1][0], b)
            else:
                intervals.append((a, b))
        return intervals

    def section_area(self, origin, normal) -> float:
        """Area of material cut by a plane."""
        size = 4 * float(np.linalg.norm(self.bounds[1] - self.bounds[0])) + 1.0
        plane = gp_Pln(gp_Pnt(*map(float, origin)), gp_Dir(*map(float, normal)))
        sheet = BRepBuilderAPI_MakeFace(plane, -size, size, -size, size).Face()
        total = 0.0
        for solid in self.solids:
            common = BRepAlgoAPI_Common(solid, sheet)
            if not common.IsDone():
                raise RuntimeError("section could not be computed")
            total += area(common.Shape())
        return total

    def gap(self, first: int, second: int) -> float:
        """Smallest distance between two bodies; zero when they touch or overlap."""
        distance = BRepExtrema_DistShapeShape(self.solids[first], self.solids[second])
        if not distance.IsDone():
            raise RuntimeError("distance could not be computed")
        return float(distance.Value())
