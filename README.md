# jfet-analyzer

**N-Channel JFET Self-Bias Design Assistant** — Individual Lab 05 project for
ENG29 2121 (Computer Programming for Electrical Engineers).

The tool answers a practical design question:

> Given `VDD`, `RD`, `IDSS` and `VP`, what source resistor `RS` do I need to
> place the self-bias Q-point at a target `IDQ` (or `VGSQ`)?

It also plots the Shockley transfer curve and checks whether the resulting
Q-point is inside the saturation region where the model is valid.

## Features

- **Transfer curve** — samples `ID = IDSS (1 − VGS/VP)²` from `VGS = VP` to
  `VGS = 0` and saves a labeled plot (`VGS` in V, `ID` in mA).
- **Single-point evaluation** — evaluates `ID` at one `VGS` and reports
  `CUTOFF` when `VGS ≤ VP`.
- **Self-bias Q-point** — solves `VGS = −ID·RS` together with the Shockley
  equation using bisection on the physical root (`VP ≤ VGS ≤ 0`).
- **RS design (Option B)** — computes `RS` from a target `IDQ` or target
  `VGSQ`, then re-solves the Q-point with the same solver to verify it.
- **Operating-region check** — reports `SATURATION`, `OHMIC`, `CUTOFF` or
  `INVALID` and warns when `VDS < VGS − VP`.
- **Input validation** — rejects `IDSS ≤ 0`, `VP ≥ 0`, `VGS > 0` and targets
  outside the model range with a clear error and exit code 2.
- **Unit safety** — CLI inputs use mA and kΩ; the model converts to SI
  (A, Ω, V) once at the boundary and converts back only for display.

## Requirements

- Python 3.10 or newer (tested with Python 3.14.2)
- `matplotlib` — the only third-party dependency

## Installation

From the project folder:

```powershell
py -m pip install -r requirements.txt
```

If `py` is not available, use `python` or `python3` instead:

```powershell
python -m pip install -r requirements.txt
```

## Usage

Run all commands from the project root (`jfet-analyzer`).

### 1. Transfer curve

```powershell
py main.py transfer --idss-ma 8 --vp -4
```

This creates `outputs/transfer_curve.png` and prints a sample table.
Use `--points` to change the number of samples and `--output` to change the
PNG path.

### 2. Evaluate one VGS value

```powershell
py main.py point --idss-ma 8 --vp -4 --vgs -2
```

Output:

```text
JFET Transfer Point
Inputs : IDSS = 8 mA, VP = -4 V, VGS = -2 V
ID     = 2.0000 mA
Region : SATURATION MODEL RANGE (VP <= VGS <= 0)
```

At `VGS = -4 V` the program reports `ID = 0.0000 mA` and `Region : CUTOFF`.
At `VGS = 0 V` it reports `ID = 8.0000 mA`.

### 3. Self-bias Q-point

```powershell
py main.py qpoint --vdd 15 --rd-kohm 2 --rs-kohm 1 --idss-ma 8 --vp -4
```

Output:

```text
JFET Self-Bias Q-Point
Inputs : VDD = 15 V, RD = 2 kOhm, RS = 1 kOhm, IDSS = 8 mA, VP = -4 V
IDQ    = 2.0000 mA
VGSQ   = -2.0000 V
VDSQ   = 9.0000 V
VD     = 11.0000 V
VS     = 2.0000 V
Region : SATURATION
Status : OK - Shockley saturation model applies.
Plot   : outputs/qpoint.png
```

With `--vdd 6` the same circuit gives `VDSQ = 0.0000 V` and:

```text
Region : OHMIC
WARNING: VDS < VGS - VP: the Shockley saturation model is not applicable (ohmic region).
Status : MODEL NOT APPLICABLE - do not report this as a verified Q-point.
```

### 4. Design RS for a target ID

```powershell
py main.py design-rs --vdd 15 --rd-kohm 2 --idss-ma 8 --vp -4 --target-id-ma 3
```

```text
JFET RS Design (Option B)
Inputs : VDD = 15 V, RD = 2 kOhm, IDSS = 8 mA, VP = -4 V
Target ID = 3 mA
Target VGS = -1.5505 V
Required RS = 516.84 Ohm = 0.5168 kOhm
JFET Self-Bias Q-Point
Inputs : VDD = 15 V, RD = 2 kOhm, RS = 0.516837 kOhm, IDSS = 8 mA, VP = -4 V
IDQ    = 3.0000 mA
VGSQ   = -1.5505 V
VDSQ   = 7.4495 V
VD     = 9.0000 V
VS     = 1.5505 V
Region : SATURATION
Status : OK - Shockley saturation model applies.
Plot   : outputs/design_rs.png
```

### 5. Design RS for a target VGS

```powershell
py main.py design-rs --vdd 15 --rd-kohm 2 --idss-ma 8 --vp -4 --target-vgs -1.5
```

This returns `RS = 480.00 Ω` and a Q-point at `IDQ = 3.1250 mA`,
`VDSQ = 7.2500 V`, `SATURATION`.

## Example Plots

![JFET transfer curve](outputs/transfer_curve.png)

![Self-bias Q-point](outputs/qpoint.png)

## Project Structure

```text
jfet-analyzer/
├── README.md
├── requirements.txt
├── main.py                     # entry point
├── src/
│   ├── __init__.py
│   ├── __main__.py             # python -m src support
│   ├── jfet_model.py           # validation + Shockley transfer model
│   ├── self_bias.py            # bisection solver + region check
│   ├── design_rs.py            # Option B: RS design from target Q-point
│   └── cli.py                  # argparse, unit conversion, plots
├── docs/
│   ├── ideas.md                # own brainstorm + AI review
│   ├── design.md               # requirements, contract, architecture
│   ├── validation.md           # manual reference + actual runs
│   └── evidence/
│       ├── README.md           # evidence index
│       ├── cli_runs.txt        # raw CLI outputs, exit codes, stderr
│       └── audit_checklist.md  # submission audit
├── scripts/
│   └── capture_evidence.py     # regenerate cli_runs.txt
└── outputs/
    ├── transfer_curve.png
    ├── qpoint.png
    ├── qpoint_warning.png
    ├── design_rs.png
    └── design_rs_vgs.png
```

## Model and Assumptions

- N-channel JFET only, with `VP < 0 V` (the lab convention `VP = VGS(off)`).
- Shockley equation is applied only for `VP ≤ VGS ≤ 0`.
- `VGS ≤ VP` → cutoff, `ID = 0 A`.
- `VGS > 0 V` is rejected as outside the lab scope.
- Self-bias assumes `IG ≈ 0`, gate grounded through `RG`, and
  `VGS = −ID·RS`.
- Saturation requires `VDS ≥ VGS − VP`; otherwise the program reports a
  warning instead of claiming a valid Q-point.
- The model is an ideal DC teaching model. It does not include temperature,
  tolerances, AC behavior or device-to-device variation.

## Verification Evidence

- [`docs/evidence/cli_runs.txt`](docs/evidence/cli_runs.txt) — raw command,
  exit code, stdout and stderr for every validation case
- [`docs/evidence/audit_checklist.md`](docs/evidence/audit_checklist.md) —
  submission checklist and audit results
- [`docs/evidence/README.md`](docs/evidence/README.md) — evidence index and
  reproduction command

Regenerate the raw evidence with:

```powershell
py scripts/capture_evidence.py
```

## Validation

`docs/validation.md` records 9 test cases:

- J1–J3: transfer model at `VGS = 0`, `VGS = VP` and `VGS = −2 V`
- J4: self-bias Q-point at `VDD = 15 V` (`2 mA`, `−2 V`, `9 V`, saturation)
- J5: `VDD = 6 V` warning (`OHMIC`, model not applicable)
- J6: invalid `VP` and `VGS` input handling
- D1–D2: RS design for target `IDQ = 3 mA` and target `VGSQ = −1.5 V`

All cases pass against hand calculations. The manual substitution for J3
(transfer) and J4 (self-bias root selection) is included in the validation
document.

## Reproducibility

```powershell
py -m pip install -r requirements.txt
py main.py transfer --idss-ma 8 --vp -4
py main.py qpoint --vdd 15 --rd-kohm 2 --rs-kohm 1 --idss-ma 8 --vp -4
py main.py design-rs --vdd 15 --rd-kohm 2 --idss-ma 8 --vp -4 --target-id-ma 3
```

The generated plots are written to `outputs/` and are committed with the
project so the results can be reviewed without re-running the code.

## Limitations

- No AC analysis, small-signal model, MOSFET or P-channel JFET.
- No web UI, SPICE co-simulation, database or multi-device circuit solving.
- `RS` is computed for an ideal device; real design should also check
  resistor tolerance and worst-case `IDSS`/`VP`.

## Author

Individual Lab 05 submission — ENG29 2121, Semester 2/2569.
