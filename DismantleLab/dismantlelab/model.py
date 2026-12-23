"""Deterministic geometry and conceptual segmentation estimates (SI units)."""
from dataclasses import dataclass
from math import pi, isfinite


def positive(name, value):
    if not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive.")


def nonnegative(name, value):
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative.")


@dataclass(frozen=True)
class Equipment:
    kind: str
    length: float
    breadth: float  # outside diameter for cylinders; width for plates
    thickness: float
    density: float

    def __post_init__(self):
        if self.kind not in ("Pipe", "Cylindrical shell", "Plate"):
            raise ValueError("Unknown equipment type.")
        for key in ("length", "breadth", "thickness", "density"):
            positive(key, getattr(self, key))
        if self.cylindrical and 2 * self.thickness >= self.breadth:
            raise ValueError("Wall thickness must be less than half the outside diameter.")

    @property
    def cylindrical(self):
        return self.kind != "Plate"

    @property
    def developed_width(self):
        return pi * (self.breadth - self.thickness) if self.cylindrical else self.breadth

    @property
    def volume(self):
        # Exact annular volume: pi * t * (D-t) * L; exact rectangular plate volume.
        return self.length * self.developed_width * self.thickness

    @property
    def mass(self):
        return self.volume * self.density


@dataclass(frozen=True)
class Plan:
    along: int
    across: int

    def __post_init__(self):
        for value in (self.along, self.across):
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 200:
                raise ValueError("Division counts must be integers between 1 and 200.")

    @property
    def pieces(self):
        return self.along * self.across


@dataclass(frozen=True)
class Assumptions:
    rate_m_h: float
    allowance_min: float
    hourly_cost: float
    per_piece_cost: float
    fixed_cost: float

    def __post_init__(self):
        positive("Effective path rate", self.rate_m_h)
        for key in ("allowance_min", "hourly_cost", "per_piece_cost", "fixed_cost"):
            nonnegative(key, getattr(self, key))


@dataclass(frozen=True)
class Limits:
    mass: float
    length: float
    developed_width: float

    def __post_init__(self):
        for key in ("mass", "length", "developed_width"):
            positive(key, getattr(self, key))


@dataclass(frozen=True)
class Result:
    plan: Plan
    piece_mass: float
    piece_length: float
    piece_width: float
    transverse_length: float
    longitudinal_length: float
    seam_count: int
    active_hours: float
    allowance_hours: float
    total_hours: float
    estimated_cost: float
    violations: tuple[str, ...]

    @property
    def cut_length(self):
        return self.transverse_length + self.longitudinal_length

    @property
    def feasible(self):
        return not self.violations


def evaluate(eq: Equipment, plan: Plan, a: Assumptions, limits: Limits) -> Result:
    n, m = plan.along, plan.across
    # A closed circumference requires m unique axial boundaries for m>1.
    # An open plate requires m-1. A single sector needs no longitudinal seam.
    across_seams = (m if m > 1 else 0) if eq.cylindrical else m - 1
    transverse = (n - 1) * eq.developed_width
    longitudinal = across_seams * eq.length
    seams = n - 1 + across_seams
    active = (transverse + longitudinal) / a.rate_m_h
    allowance = seams * a.allowance_min / 60
    hours = active + allowance
    mass = eq.mass / plan.pieces
    length, width = eq.length / n, eq.developed_width / m
    violations = tuple(name for name, val, cap in (
        ("Piece mass", mass, limits.mass),
        ("Axial length", length, limits.length),
        ("Developed width", width, limits.developed_width),
    ) if val > cap * (1 + 1e-12))
    return Result(plan, mass, length, width, transverse, longitudinal, seams,
                  active, allowance, hours,
                  hours * a.hourly_cost + plan.pieces * a.per_piece_cost + a.fixed_cost,
                  violations)


def search(eq, assumptions, limits, max_along=30, max_across=24, objective="Estimated cost"):
    # Enumerate a bounded integer design space, keeping only passing scenarios.
    Plan(max_along, max_across)
    keys = {
        "Estimated cost": lambda r: (r.estimated_cost, r.total_hours, r.plan.pieces),
        "Estimated time": lambda r: (r.total_hours, r.estimated_cost, r.plan.pieces),
        "Piece count": lambda r: (r.plan.pieces, r.estimated_cost, r.total_hours),
    }
    if objective not in keys:
        raise ValueError("Unknown objective.")
    results = (evaluate(eq, Plan(i, j), assumptions, limits)
               for i in range(1, max_along + 1) for j in range(1, max_across + 1))
    return sorted((r for r in results if r.feasible), key=keys[objective])


def result_row(r: Result):
    return {
        "Axial divisions": r.plan.along, "Across divisions": r.plan.across,
        "Pieces": r.plan.pieces, "Piece mass (kg)": r.piece_mass,
        "Piece length (m)": r.piece_length, "Developed width (m)": r.piece_width,
        "Path length (m)": r.cut_length, "Seam lines": r.seam_count,
        "Active time (h)": r.active_hours, "Allowance (h)": r.allowance_hours,
        "Total time (h)": r.total_hours, "Estimated cost": r.estimated_cost,
        "Passes limits": r.feasible, "Exceeded limits": "; ".join(r.violations),
    }
