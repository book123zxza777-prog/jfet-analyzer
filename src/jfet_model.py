"""N-channel JFET DC transfer model based on the Shockley equation.

Model scope:
    VP < 0 V, IDSS > 0 A, VP <= VGS <= 0 V (saturation region).
"""

from __future__ import annotations

from dataclasses import dataclass


class ModelInputError(ValueError):
    """Raised when an input is outside the supported model scope."""


def validate_device(idss_a: float, vp_v: float) -> None:
    """Validate the JFET parameters used by the Shockley model."""
    if idss_a <= 0.0:
        raise ModelInputError("IDSS must be greater than 0 A.")
    if vp_v >= 0.0:
        raise ModelInputError("VP must be negative for an N-channel JFET (VP < 0 V).")


def transfer_current(vgs_v: float, idss_a: float, vp_v: float) -> float:
    """Return drain current ID in amperes for a given VGS in volts.

    Cutoff (VGS <= VP) returns 0 A. VGS > 0 V is rejected because it is
    outside the scope of this lab.
    """
    validate_device(idss_a, vp_v)
    if vgs_v > 0.0:
        raise ModelInputError("VGS > 0 V is outside the model scope of this lab.")
    if vgs_v <= vp_v:
        return 0.0
    return idss_a * (1.0 - vgs_v / vp_v) ** 2


@dataclass(frozen=True)
class TransferSample:
    """One point on the transfer characteristic."""

    vgs_v: float
    id_a: float


def transfer_curve(idss_a: float, vp_v: float, points: int = 101) -> list[TransferSample]:
    """Sample ID(VGS) from VGS = VP (cutoff) to VGS = 0 (IDSS)."""
    validate_device(idss_a, vp_v)
    if points < 2:
        raise ModelInputError("At least 2 curve points are required.")
    step_v = -vp_v / (points - 1)
    samples: list[TransferSample] = []
    for index in range(points):
        vgs_v = vp_v + index * step_v
        if index == points - 1:
            vgs_v = 0.0
        samples.append(
            TransferSample(vgs_v=vgs_v, id_a=transfer_current(vgs_v, idss_a, vp_v))
        )
    return samples
