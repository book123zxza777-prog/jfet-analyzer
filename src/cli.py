"""Command-line interface for the jfet-analyzer project."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .design_rs import design_rs_for_target_id, design_rs_for_target_vgs
from .jfet_model import ModelInputError, transfer_current, transfer_curve
from .self_bias import QPoint, solve_self_bias

TEAL = "#07766e"
NAVY = "#103658"
WARM = "#a65a2c"


def _ma(amperes: float) -> float:
    return amperes * 1e3


def _kohm(ohms: float) -> float:
    return ohms / 1e3


def _print_qpoint(
    qpoint: QPoint,
    vdd_v: float,
    rd_ohm: float,
    rs_ohm: float,
    idss_a: float,
    vp_v: float,
) -> None:
    print("JFET Self-Bias Q-Point")
    print(
        f"Inputs : VDD = {vdd_v:g} V, RD = {_kohm(rd_ohm):g} kOhm, "
        f"RS = {_kohm(rs_ohm):g} kOhm, IDSS = {_ma(idss_a):g} mA, VP = {vp_v:g} V"
    )
    print(f"IDQ    = {_ma(qpoint.id_a):.4f} mA")
    print(f"VGSQ   = {qpoint.vgs_v:.4f} V")
    print(f"VDSQ   = {qpoint.vds_v:.4f} V")
    print(f"VD     = {qpoint.vd_v:.4f} V")
    print(f"VS     = {qpoint.vs_v:.4f} V")
    print(f"Region : {qpoint.region}")
    if qpoint.warnings:
        for warning in qpoint.warnings:
            print(f"WARNING: {warning}")
        print("Status : MODEL NOT APPLICABLE - do not report this as a verified Q-point.")
    else:
        print("Status : OK - Shockley saturation model applies.")


def _plot_transfer(ax, idss_a: float, vp_v: float, samples: int = 201) -> None:
    curve = transfer_curve(idss_a, vp_v, samples)
    ax.plot(
        [sample.vgs_v for sample in curve],
        [_ma(sample.id_a) for sample in curve],
        color=TEAL,
        linewidth=2.4,
        label="Shockley transfer curve",
    )
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.grid(True, alpha=0.35)
    ax.set_xlim(vp_v, 0.0)
    ax.set_ylim(bottom=0.0)


def _save_plot(fig, path: str) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)
    print(f"Plot   : {output}")


def cmd_transfer(args: argparse.Namespace) -> int:
    idss_a = args.idss_ma * 1e-3
    samples = transfer_curve(idss_a, args.vp, args.points)

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    _plot_transfer(ax, idss_a, args.vp)
    ax.set_title("N-Channel JFET Transfer Characteristic (Shockley Model)")
    _save_plot(fig, args.output)

    print("JFET Transfer Characteristic")
    print(f"Inputs : IDSS = {args.idss_ma:g} mA, VP = {args.vp:g} V")
    print(
        f"Model  : ID = IDSS * (1 - VGS/VP)^2 for "
        f"{args.vp:g} V <= VGS <= 0 V"
    )
    print("VGS (V)    ID (mA)")
    print("--------   -------")
    count = len(samples)
    indices = sorted({round(index * (count - 1) / 10) for index in range(11)})
    for index in indices:
        sample = samples[index]
        print(f"{sample.vgs_v:8.3f}   {_ma(sample.id_a):7.3f}")
    return 0


def cmd_point(args: argparse.Namespace) -> int:
    idss_a = args.idss_ma * 1e-3
    id_a = transfer_current(args.vgs, idss_a, args.vp)

    print("JFET Transfer Point")
    print(
        f"Inputs : IDSS = {args.idss_ma:g} mA, VP = {args.vp:g} V, "
        f"VGS = {args.vgs:g} V"
    )
    print(f"ID     = {_ma(id_a):.4f} mA")
    if args.vgs <= args.vp:
        print("Region : CUTOFF (VGS <= VP, ID = 0)")
    else:
        print("Region : SATURATION MODEL RANGE (VP <= VGS <= 0)")
    return 0


def cmd_qpoint(args: argparse.Namespace) -> int:
    vdd_v = args.vdd
    rd_ohm = args.rd_kohm * 1e3
    rs_ohm = args.rs_kohm * 1e3
    idss_a = args.idss_ma * 1e-3

    qpoint = solve_self_bias(vdd_v, rd_ohm, rs_ohm, idss_a, args.vp)
    _print_qpoint(qpoint, vdd_v, rd_ohm, rs_ohm, idss_a, args.vp)

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    _plot_transfer(ax, idss_a, args.vp)
    vgs_line = [0.0, max(args.vp, -idss_a * rs_ohm)]
    id_line = [-vgs_v / rs_ohm for vgs_v in vgs_line]
    ax.plot(
        vgs_line,
        [_ma(id_a) for id_a in id_line],
        linestyle="--",
        color=NAVY,
        linewidth=1.8,
        label="Self-bias line VGS = -ID*RS",
    )
    ax.scatter(
        [qpoint.vgs_v],
        [_ma(qpoint.id_a)],
        s=70,
        color=WARM,
        edgecolor="white",
        linewidth=1.5,
        zorder=5,
        label="Q-point",
    )
    ax.annotate(
        "Q",
        (qpoint.vgs_v, _ma(qpoint.id_a)),
        textcoords="offset points",
        xytext=(8, 8),
        color=WARM,
        fontweight="bold",
    )
    title = f"JFET Self-Bias Q-Point ({qpoint.region})"
    if qpoint.warnings:
        title += " - MODEL NOT APPLICABLE"
    ax.set_title(title)
    ax.text(
        0.03,
        0.96,
        f"IDQ = {_ma(qpoint.id_a):.3f} mA\n"
        f"VGSQ = {qpoint.vgs_v:.3f} V\n"
        f"VDSQ = {qpoint.vds_v:.3f} V",
        transform=ax.transAxes,
        va="top",
        fontsize=8,
        bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.85},
    )
    ax.legend(loc="upper right", fontsize=8)
    _save_plot(fig, args.output)
    return 0


def cmd_design_rs(args: argparse.Namespace) -> int:
    vdd_v = args.vdd
    rd_ohm = args.rd_kohm * 1e3
    idss_a = args.idss_ma * 1e-3

    if args.target_id_ma is not None:
        result = design_rs_for_target_id(
            vdd_v, rd_ohm, idss_a, args.vp, args.target_id_ma * 1e-3
        )
        target_text = f"Target ID = {args.target_id_ma:g} mA"
    else:
        result = design_rs_for_target_vgs(
            vdd_v, rd_ohm, idss_a, args.vp, args.target_vgs
        )
        target_text = f"Target VGS = {args.target_vgs:g} V"

    print("JFET RS Design (Option B)")
    print(
        f"Inputs : VDD = {vdd_v:g} V, RD = {args.rd_kohm:g} kOhm, "
        f"IDSS = {args.idss_ma:g} mA, VP = {args.vp:g} V"
    )
    print(target_text)
    if args.target_id_ma is not None:
        print(f"Target VGS = {result.target_vgs_v:.4f} V")
    print(
        f"Required RS = {result.rs_ohm:.2f} Ohm "
        f"= {_kohm(result.rs_ohm):.4f} kOhm"
    )
    _print_qpoint(result.qpoint, vdd_v, rd_ohm, result.rs_ohm, idss_a, args.vp)
    if result.warnings and not result.qpoint.warnings:
        for warning in result.warnings:
            print(f"WARNING: {warning}")

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    _plot_transfer(ax, idss_a, args.vp)
    ax.scatter(
        [result.qpoint.vgs_v],
        [_ma(result.qpoint.id_a)],
        s=70,
        color=WARM,
        edgecolor="white",
        linewidth=1.5,
        zorder=5,
        label="Designed Q-point",
    )
    ax.annotate(
        f"Q\nRS = {result.rs_ohm:.0f} Ohm",
        (result.qpoint.vgs_v, _ma(result.qpoint.id_a)),
        textcoords="offset points",
        xytext=(8, 8),
        color=WARM,
        fontweight="bold",
    )
    ax.set_title("JFET Bias Design: Target Q-Point")
    ax.legend(loc="upper right", fontsize=8)
    _save_plot(fig, args.output)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jfet-analyzer",
        description=(
            "N-channel JFET DC analyzer: Shockley transfer curve, self-bias "
            "Q-point, and RS design for a target operating point. "
            "Inputs use mA and kOhm; the solver converts internally to SI."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    transfer = subparsers.add_parser(
        "transfer", help="Generate the transfer curve and a plot."
    )
    transfer.add_argument("--idss-ma", type=float, required=True, help="IDSS in mA (> 0)")
    transfer.add_argument("--vp", type=float, required=True, help="VP in V (< 0)")
    transfer.add_argument("--points", type=int, default=101, help="Number of curve samples")
    transfer.add_argument(
        "--output", default="outputs/transfer_curve.png", help="PNG output path"
    )
    transfer.set_defaults(func=cmd_transfer)

    point = subparsers.add_parser(
        "point", help="Evaluate ID at one VGS value."
    )
    point.add_argument("--idss-ma", type=float, required=True, help="IDSS in mA (> 0)")
    point.add_argument("--vp", type=float, required=True, help="VP in V (< 0)")
    point.add_argument("--vgs", type=float, required=True, help="VGS in V (VP <= VGS <= 0)")
    point.set_defaults(func=cmd_point)

    qpoint = subparsers.add_parser(
        "qpoint", help="Solve the self-bias Q-point and check the region."
    )
    qpoint.add_argument("--vdd", type=float, required=True, help="VDD in V (> 0)")
    qpoint.add_argument("--rd-kohm", type=float, required=True, help="RD in kOhm (> 0)")
    qpoint.add_argument("--rs-kohm", type=float, required=True, help="RS in kOhm (> 0)")
    qpoint.add_argument("--idss-ma", type=float, required=True, help="IDSS in mA (> 0)")
    qpoint.add_argument("--vp", type=float, required=True, help="VP in V (< 0)")
    qpoint.add_argument(
        "--output", default="outputs/qpoint.png", help="PNG output path"
    )
    qpoint.set_defaults(func=cmd_qpoint)

    design = subparsers.add_parser(
        "design-rs", help="Choose RS for a target ID or target VGS."
    )
    design.add_argument("--vdd", type=float, required=True, help="VDD in V (> 0)")
    design.add_argument("--rd-kohm", type=float, required=True, help="RD in kOhm (> 0)")
    design.add_argument("--idss-ma", type=float, required=True, help="IDSS in mA (> 0)")
    design.add_argument("--vp", type=float, required=True, help="VP in V (< 0)")
    target = design.add_mutually_exclusive_group(required=True)
    target.add_argument(
        "--target-id-ma", type=float, help="Desired IDQ in mA (0 < ID < IDSS)"
    )
    target.add_argument(
        "--target-vgs", type=float, help="Desired VGSQ in V (VP < VGS < 0)"
    )
    design.add_argument(
        "--output", default="outputs/design_rs.png", help="PNG output path"
    )
    design.set_defaults(func=cmd_design_rs)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ModelInputError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
