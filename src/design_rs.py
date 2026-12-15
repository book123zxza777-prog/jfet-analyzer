"""Option B: design RS for a requested operating point.

Given VDD, RD, IDSS and VP, compute the source resistor RS that places the
self-bias Q-point at a target ID (or a target VGS), then verify the result
with the same solver used by the normal self-bias analysis.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .jfet_model import ModelInputError, transfer_current, validate_device
from .self_bias import QPoint, solve_self_bias

RELATIVE_TOLERANCE = 1e-6


@dataclass(frozen=True)
class DesignResult:
    """Result of an RS design request."""

    rs_ohm: float
    target_id_a: float
    target_vgs_v: float
    qpoint: QPoint
    warnings: tuple[str, ...] = ()


def _finish(
    vdd_v: float,
    rd_ohm: float,
    idss_a: float,
    vp_v: float,
    target_id_a: float,
    target_vgs_v: float,
    rs_ohm: float,
) -> DesignResult:
    qpoint = solve_self_bias(vdd_v, rd_ohm, rs_ohm, idss_a, vp_v)
    warnings = list(qpoint.warnings)
    tolerance = max(1e-9, RELATIVE_TOLERANCE * target_id_a)
    if abs(qpoint.id_a - target_id_a) > tolerance:
        warnings.append("The solver did not reproduce the target ID within tolerance.")
    return DesignResult(
        rs_ohm=rs_ohm,
        target_id_a=target_id_a,
        target_vgs_v=target_vgs_v,
        qpoint=qpoint,
        warnings=tuple(warnings),
    )


def design_rs_for_target_id(
    vdd_v: float,
    rd_ohm: float,
    idss_a: float,
    vp_v: float,
    target_id_a: float,
) -> DesignResult:
    """Compute RS so that IDQ equals target_id_a (must satisfy 0 < ID < IDSS)."""
    validate_device(idss_a, vp_v)
    if not 0.0 < target_id_a < idss_a:
        raise ModelInputError("Target ID must satisfy 0 < ID < IDSS.")

    target_vgs_v = vp_v * (1.0 - math.sqrt(target_id_a / idss_a))
    rs_ohm = -target_vgs_v / target_id_a
    return _finish(
        vdd_v, rd_ohm, idss_a, vp_v, target_id_a, target_vgs_v, rs_ohm
    )


def design_rs_for_target_vgs(
    vdd_v: float,
    rd_ohm: float,
    idss_a: float,
    vp_v: float,
    target_vgs_v: float,
) -> DesignResult:
    """Compute RS so that VGSQ equals target_vgs_v (must satisfy VP < VGS < 0)."""
    validate_device(idss_a, vp_v)
    if not vp_v < target_vgs_v < 0.0:
        raise ModelInputError("Target VGS must satisfy VP < VGS < 0 V.")

    target_id_a = transfer_current(target_vgs_v, idss_a, vp_v)
    rs_ohm = -target_vgs_v / target_id_a
    return _finish(
        vdd_v, rd_ohm, idss_a, vp_v, target_id_a, target_vgs_v, rs_ohm
    )
