# Lab 05 — Validation Record

> ทุกค่าที่บันทึกในไฟล์นี้มาจากการรันโปรแกรมจริงในโฟลเดอร์ `jfet-analyzer`
> ไม่ได้คัดลอกมาจากกราฟหรือคำตอบของ AI
>
> หลักฐานคำสั่ง/ผลรันดิบ: [`evidence/cli_runs.txt`](evidence/cli_runs.txt)
> · Checklist: [`evidence/audit_checklist.md`](evidence/audit_checklist.md)

## 1. Test Setup

- **Device under test:** N-channel JFET, `IDSS = 8 mA`, `VP = −4 V`
- **Model:** `ID = IDSS (1 − VGS/VP)²` สำหรับ `VP ≤ VGS ≤ 0`
- **Self-bias:** `VG ≈ 0`, `VGS = −ID·RS`, `VDS = VDD − ID(RD + RS)`
- **Saturation check:** `VDS ≥ VGS − VP`
- **Environment:** Python 3.14.2, matplotlib 3.11.2, Windows
- **Working directory:** `jfet-analyzer`
- **คำสั่งพื้นฐาน:** `py main.py <command> ...` (ใช้ `python` แทนได้หากอยู่ใน PATH)

## 2. Summary Table

| Case | Input / Condition | Expected | Observed | Result |
|---|---|---|---|---|
| **J1** | `IDSS = 8 mA`, `VP = −4 V`, `VGS = 0 V` | `ID = 8.0000 mA` | `ID = 8.0000 mA` | **PASS** |
| **J2** | `IDSS = 8 mA`, `VP = −4 V`, `VGS = −4 V` | `ID = 0.0000 mA` (Cutoff) | `ID = 0.0000 mA`, Region = CUTOFF | **PASS** |
| **J3** | `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V` | `ID = 2.0000 mA` | `ID = 2.0000 mA` | **PASS** |
| **J4** | `VDD = 15 V`, `RD = 2 kΩ`, `RS = 1 kΩ`, `IDSS = 8 mA`, `VP = −4 V` | `IDQ = 2.0000 mA`, `VGSQ = −2.0000 V`, `VDSQ = 9.0000 V`, `SATURATION` | `IDQ = 2.0000 mA`, `VGSQ = −2.0000 V`, `VDSQ = 9.0000 V`, `SATURATION` | **PASS** |
| **J5** | เปลี่ยนเฉพาะ `VDD = 6 V` จาก J4 | Q-point เดิม แต่ `VDSQ ≈ 0 V` และต้องมี Warning ว่า `VDS < VGS − VP` | `VDSQ ≈ 0.0000 V`, Region = `OHMIC`, มี Warning และ `MODEL NOT APPLICABLE` | **PASS** |
| **J6a** | `VP = +2 V` | Error และ Exit code 2 | `ERROR: VP must be negative for an N-channel JFET (VP < 0 V).` Exit code 2 | **PASS** |
| **J6b** | `VGS = +1 V` (โหมด `point`) | Error และ Exit code 2 | `ERROR: VGS > 0 V is outside the model scope of this lab.` Exit code 2 | **PASS** |
| **D1** | `VDD = 15 V`, `RD = 2 kΩ`, `IDSS = 8 mA`, `VP = −4 V`, target `IDQ = 3 mA` | `RS ≈ 516.84 Ω`, `IDQ ≈ 3.0000 mA`, `SATURATION` | `RS = 516.84 Ω`, `IDQ = 3.0000 mA`, `VGSQ = −1.5505 V`, `VDSQ = 7.4495 V`, `SATURATION` | **PASS** |
| **D2** | เงื่อนไขเดิม แต่ target `VGSQ = −1.5 V` | `RS = 480.00 Ω`, `IDQ = 3.1250 mA`, `SATURATION` | `RS = 480.00 Ω`, `IDQ = 3.1250 mA`, `VDSQ = 7.2500 V`, `SATURATION` | **PASS** |

> หมายเหตุ: J5 แสดง `VDSQ` เป็นค่าประมาณ `0.0000 V` เนื่องจาก Bisection มีความคลาดเคลื่อนระดับ `1e-12 V` ซึ่งเล็กมากเมื่อเทียบกับระดับแรงดันของวงจร

## 3. Manual Reference Calculations

### 3.1 J3 — Transfer Model (แทนสมการ Shockley)

```text
ID = IDSS (1 − VGS/VP)²
   = 8 mA × (1 − (−2 V)/(−4 V))²
   = 8 mA × (1 − 0.5)²
   = 8 mA × 0.25
   = 2.0000 mA
```

โปรแกรมรายงาน `2.0000 mA` ตรงกับมือ → **PASS**

### 3.2 J4 — Self-Bias (แก้สมการร่วมและเลือกราก)

ใช้ `RS = 1 kΩ` ดังนั้น `VGS = −ID × 1 kΩ` (เมื่อ ID เป็น mA จะได้ VGS เป็น V):

```text
ID = 8 (1 − ID/4)²
ID = 8 (1 − 0.5ID + ID²/16)
ID = 8 − 4ID + 0.5ID²
0.5ID² − 5ID + 8 = 0
ID² − 10ID + 16 = 0
ID = (10 ± √(100 − 64)) / 2 = (10 ± 6) / 2
```

รากสองค่าคือ `ID = 2 mA` และ `ID = 8 mA`

- `ID = 8 mA` → `VGS = −8 V` ซึ่งน้อยกว่า `VP = −4 V` → อยู่นอกช่วง `VP ≤ VGS ≤ 0` **ปฏิเสธ**
- `ID = 2 mA` → `VGS = −2 V` อยู่ในช่วง → **Physical Root**

ตรวจต่อ:

```text
VGSQ = −IDQ × RS = −2 mA × 1 kΩ = −2.0000 V
VDSQ = VDD − IDQ(RD + RS) = 15 − 2 mA × 3 kΩ = 9.0000 V
VGSQ − VP = −2 − (−4) = 2 V
VDSQ = 9 V ≥ 2 V → SATURATION
```

โปรแกรมรายงาน `IDQ = 2.0000 mA`, `VGSQ = −2.0000 V`, `VDSQ = 9.0000 V`, `SATURATION` → **PASS**

### 3.3 J5 — Model Limit (Warning)

ใช้ Q-point เดิม `IDQ = 2 mA` แต่ `VDD = 6 V`:

```text
VDSQ = 6 − 2 mA × 3 kΩ = 0.0000 V
VGSQ − VP = 2 V
0 V < 2 V → ไม่อยู่ใน Saturation
```

โปรแกรมต้องไม่รายงานว่าคำตอบนี้ใช้ได้:

```text
Region : OHMIC
WARNING: VDS < VGS - VP: the Shockley saturation model is not applicable (ohmic region).
Status : MODEL NOT APPLICABLE - do not report this as a verified Q-point.
```

→ **PASS** (ตรวจว่าโปรแกรมเตือนจริง ไม่ใช่แสดงผลสำเร็จหลอก)

### 3.4 D1 — Design RS for Target ID (Option B)

เป้าหมาย `IDQ = 3 mA`, `IDSS = 8 mA`, `VP = −4 V`:

```text
VGS,target = VP (1 − √(IDQ/IDSS))
           = −4 (1 − √(3/8))
           = −4 (1 − 0.612372)
           = −1.550510 V

RS = −VGS,target / IDQ
   = 1.550510 V / 3 mA
   = 0.516837 kΩ
   = 516.84 Ω
```

ตรวจ Q-point ที่ได้:

```text
VGSQ = −3 mA × 0.516837 kΩ = −1.550510 V
VDSQ = 15 − 3 mA × (2 + 0.516837) kΩ
     = 15 − 7.550510
     = 7.449490 V
VGSQ − VP = −1.550510 − (−4) = 2.449490 V
VDSQ = 7.449490 V ≥ 2.449490 V → SATURATION
```

โปรแกรมรายงาน `RS = 516.84 Ω`, `IDQ = 3.0000 mA`, `VGSQ = −1.5505 V`, `VDSQ = 7.4495 V`, `SATURATION` → **PASS**

## 4. Actual CLI Runs

### J1 — Transfer at VGS = 0 V

```text
$ py main.py point --idss-ma 8 --vp -4 --vgs 0
JFET Transfer Point
Inputs : IDSS = 8 mA, VP = -4 V, VGS = 0 V
ID     = 8.0000 mA
Region : SATURATION MODEL RANGE (VP <= VGS <= 0)
```

### J2 — Cutoff at VGS = VP

```text
$ py main.py point --idss-ma 8 --vp -4 --vgs -4
JFET Transfer Point
Inputs : IDSS = 8 mA, VP = -4 V, VGS = -4 V
ID     = 0.0000 mA
Region : CUTOFF (VGS <= VP, ID = 0)
```

### J3 — Transfer at VGS = −2 V

```text
$ py main.py point --idss-ma 8 --vp -4 --vgs -2
JFET Transfer Point
Inputs : IDSS = 8 mA, VP = -4 V, VGS = -2 V
ID     = 2.0000 mA
Region : SATURATION MODEL RANGE (VP <= VGS <= 0)
```

### J4 — Self-Bias Q-Point

```text
$ py main.py qpoint --vdd 15 --rd-kohm 2 --rs-kohm 1 --idss-ma 8 --vp -4
JFET Self-Bias Q-Point
Inputs : VDD = 15 V, RD = 2 kOhm, RS = 1 kOhm, IDSS = 8 mA, VP = -4 V
IDQ    = 2.0000 mA
VGSQ   = -2.0000 V
VDSQ   = 9.0000 V
VD     = 11.0000 V
VS     = 2.0000 V
Region : SATURATION
Status : OK - Shockley saturation model applies.
Plot   : outputs\qpoint.png
```

### J5 — Low VDD Warning

```text
$ py main.py qpoint --vdd 6 --rd-kohm 2 --rs-kohm 1 --idss-ma 8 --vp -4 --output outputs/qpoint_warning.png
JFET Self-Bias Q-Point
Inputs : VDD = 6 V, RD = 2 kOhm, RS = 1 kOhm, IDSS = 8 mA, VP = -4 V
IDQ    = 2.0000 mA
VGSQ   = -2.0000 V
VDSQ   = 0.0000 V
VD     = 2.0000 V
VS     = 2.0000 V
Region : OHMIC
WARNING: VDS < VGS - VP: the Shockley saturation model is not applicable (ohmic region).
Status : MODEL NOT APPLICABLE - do not report this as a verified Q-point.
Plot   : outputs\qpoint_warning.png
```

### J6a — Invalid VP

```text
$ py main.py point --idss-ma 8 --vp 2 --vgs -1; Write-Output "EXIT_CODE=$LASTEXITCODE"
ERROR: VP must be negative for an N-channel JFET (VP < 0 V).
EXIT_CODE=2
```

### J6b — Invalid VGS

```text
$ py main.py point --idss-ma 8 --vp -4 --vgs 1; Write-Output "EXIT_CODE=$LASTEXITCODE"
ERROR: VGS > 0 V is outside the model scope of this lab.
EXIT_CODE=2
```

### D1 — Design RS for Target ID = 3 mA

```text
$ py main.py design-rs --vdd 15 --rd-kohm 2 --idss-ma 8 --vp -4 --target-id-ma 3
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
Plot   : outputs\design_rs.png
```

### D2 — Design RS for Target VGS = −1.5 V

```text
$ py main.py design-rs --vdd 15 --rd-kohm 2 --idss-ma 8 --vp -4 --target-vgs -1.5 --output outputs/design_rs_vgs.png
JFET RS Design (Option B)
Inputs : VDD = 15 V, RD = 2 kOhm, IDSS = 8 mA, VP = -4 V
Target VGS = -1.5 V
Required RS = 480.00 Ohm = 0.4800 kOhm
JFET Self-Bias Q-Point
Inputs : VDD = 15 V, RD = 2 kOhm, RS = 0.48 kOhm, IDSS = 8 mA, VP = -4 V
IDQ    = 3.1250 mA
VGSQ   = -1.5000 V
VDSQ   = 7.2500 V
VD     = 8.7500 V
VS     = 1.5000 V
Region : SATURATION
Status : OK - Shockley saturation model applies.
Plot   : outputs\design_rs_vgs.png
```

## 5. Conclusion

- Transfer Model ผ่าน J1–J3 ตรงกับสมการ Shockley ทั้งค่าที่ `VGS = 0`, `VGS = VP` และ `VGS = −2 V`
- Self-Bias Solver ผ่าน J4 โดยเลือกราก `ID = 2 mA` ที่อยู่ในช่วง `VP ≤ VGS ≤ 0` และตรวจ Saturation ถูกต้อง
- J5 ยืนยันว่าโปรแกรมแสดง Warning เมื่อ `VDD` ต่ำจน `VDS` ไม่ผ่านเงื่อนไข ไม่รายงานผลว่าสำเร็จ
- J6 ยืนยันว่า Input Validation ทำงานและ Exit code เป็น 2
- โหมด Option B (D1, D2) คำนวณ `RS` ได้ตรงกับสมการมือ และตรวจ Q-point ด้วย Solver เดียวกัน
