"""DC self-bias analysis for an N-channel JFET.

Circuit assumptions:
    Gate is grounded through RG, source is grounded through RS, drain is
    connected through RD to VDD. Because IG is approximately zero:
        VG = 0 V, VS = ID * RS, VGS = -ID * RS.
"""

from __future__ import annotations

from dataclasses import dataclass

from .jfet_model import ModelInputError, transfer_current, validate_device

SATURATION = "SATURATION"
OHMIC = "OHMIC"
CUTOFF = "CUTOFF"
INVALID = "INVALID"

BISECTION_ITERATIONS = 200
CURRENT_TOLERANCE_A = 1e-15


@dataclass(frozen=True)
class QPoint:
    """Solved DC operating point. All electrical values are in SI units."""

    id_a: float
    vgs_v: float
    vds_v: float
    vd_v: float
    vs_v: float
    region: str
    warnings: tuple[str, ...] = ()


def validate_bias_inputs(
    vdd_v: float, rd_ohm: float, rs_ohm: float, idss_a: float, vp_v: float
) -> None:
    """Validate all self-bias inputs before solving."""
    validate_device(idss_a, vp_v)
    if vdd_v <= 0.0:
        raise ModelInputError("VDD must be greater than 0 V.")
    if rd_ohm <= 0.0:
        raise ModelInputError("RD must be greater than 0 ohm.")
    if rs_ohm <= 0.0:
        raise ModelInputError("RS must be greater than 0 ohm for self-bias.")


def _residual(id_a: float, rs_ohm: float, idss_a: float, vp_v: float) -> float:
    """Return ID_shockley(VGS = -ID*RS) - ID."""
    vgs_v = -id_a * rs_ohm
    return transfer_current(vgs_v, idss_a, vp_v) - id_a


def evaluate_qpoint(
    id_a: float,
    vdd_v: float,
    rd_ohm: float,
    rs_ohm: float,
    idss_a: float,
    vp_v: float,
) -> QPoint:
    """Build a Q-point and classify its operating region."""
    vgs_v = -id_a * rs_ohm
    vs_v = id_a * rs_ohm
    vd_v = vdd_v - id_a * rd_ohm
    vds_v = vd_v - vs_v
    warnings: list[str] = []

    if id_a <= CURRENT_TOLERANCE_A:
        region = CUTOFF
        warnings.append("The device is at cutoff; no usable Q-point exists.")
    elif vds_v < 0.0:
        region = INVALID
        warnings.append("VDS < 0 V: this bias solution is not physical.")
    elif vds_v < vgs_v - vp_v:
        region = OHMIC
        warnings.append(
            "VDS < VGS - VP: the Shockley saturation model is not applicable "
            "(ohmic region)."
        )
    else:
        region = SATURATION

    if not (vp_v <= vgs_v <= 0.0):
        warnings.append("VGS is outside the model range VP <= VGS <= 0 V.")

    return QPoint(
        id_a=id_a,
        vgs_v=vgs_v,
        vds_v=vds_v,
        vd_v=vd_v,
        vs_v=vs_v,
        region=region,
        warnings=tuple(warnings),
    )


def solve_self_bias(
    vdd_v: float,
    rd_ohm: float,
    rs_ohm: float,
    idss_a: float,
    vp_v: float,
) -> QPoint:
    """Solve the DC self-bias Q-point with bisection on the physical root.

    The search interval is [0, min(IDSS, |VP| / RS)]. On this interval the
    Shockley current is above the self-bias line at ID = 0 and below it at
    the upper bound, so a root is guaranteed. The second mathematical root
    (VGS < VP) is outside the model range and is never selected.
    """
    validate_bias_inputs(vdd_v, rd_ohm, rs_ohm, idss_a, vp_v)

    lo_a = 0.0
    hi_a = min(idss_a, abs(vp_v) / rs_ohm)

    for _ in range(BISECTION_ITERATIONS):
        mid_a = 0.5 * (lo_a + hi_a)
        if _residual(mid_a, rs_ohm, idss_a, vp_v) > 0.0:
            lo_a = mid_a
        else:
            hi_a = mid_a
        if hi_a - lo_a <= CURRENT_TOLERANCE_A:
            break

    idq_a = 0.5 * (lo_a + hi_a)
    return evaluate_qpoint(idq_a, vdd_v, rd_ohm, rs_ohm, idss_a, vp_v)
