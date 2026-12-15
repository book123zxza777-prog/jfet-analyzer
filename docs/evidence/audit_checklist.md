# Lab 05 — Submission Audit Checklist

> Audit baseline: commit `22dc8ef` (before this evidence folder was added).
> หลักฐานการรันดิบอยู่ใน [`cli_runs.txt`](cli_runs.txt)

## 1. Submission Checklist

| รายการที่ใบงานกำหนด | สถานะ | หลักฐาน |
|---|---|---|
| New Git repository + README | ✅ | repo ใหม่ `jfet-analyzer`, branch `main`, `README.md` |
| `docs/ideas.md` (Student idea → AI review) | ✅ | `## Before AI` 5 องค์ประกอบ + `## AI Review` 5 ข้อ |
| `docs/design.md` + Architecture Diagram | ✅ | FR 6, NFR 4, AC 8, Mermaid + ASCII data flow, approval line |
| Working Transfer Model + Self-Bias PoC | ✅ | `src/jfet_model.py`, `src/self_bias.py`, `src/design_rs.py`, `src/cli.py` |
| Transfer Curve มีแกนและหน่วยครบ | ✅ | `outputs/transfer_curve.png` — `VGS (V)`, `ID (mA)` |
| `docs/validation.md` อย่างน้อย 4 cases | ✅ | 9 cases: J1–J6, D1–D2 พร้อม Expected/Observed/PASS |
| GitHub URL + Commit SHA | ✅ | remote `book123zxza777-prog/jfet-analyzer` (ตรวจด้วย `git ls-remote`) |

## 2. Content Counts

| รายการ | จำนวนที่พบ | เกณฑ์ขั้นต่ำ |
|---|---|---|
| Functional Requirements | 6 | 3 |
| Non-functional Requirements | 4 | 2 |
| Acceptance Criteria | 8 | 4 |
| Validation cases | 9 | 4 |
| Manual reference calculations | 2 (Transfer J3, Self-Bias J4) | 2 |
| Evidence plots | 5 PNG | 1 (Transfer Curve) |

## 3. Smoke Test Results (actual runs)

| Case | ผลที่ได้ | สถานะ |
|---|---|---|
| J1 `VGS = 0` | `ID = 8.0000 mA` | PASS |
| J2 `VGS = VP = −4 V` | `ID = 0.0000 mA`, CUTOFF | PASS |
| J3 `VGS = −2 V` | `ID = 2.0000 mA` | PASS |
| J4 `VDD = 15 V` | `2.0000 mA / −2.0000 V / 9.0000 V`, SATURATION | PASS |
| J5 `VDD = 6 V` | `VDSQ = 0.0000 V`, OHMIC + warning | PASS |
| J6a `VP = +2 V` | `ERROR: VP must be negative...`, exit 2 | PASS |
| J6b `VGS = +1 V` | `ERROR: VGS > 0 V is outside...`, exit 2 | PASS |
| D1 target `IDQ = 3 mA` | `RS = 516.84 Ω`, Q-point 3.0000 mA / 7.4495 V, SATURATION | PASS |
| D2 target `VGSQ = −1.5 V` | `RS = 480.00 Ω`, Q-point 3.1250 mA / 7.2500 V, SATURATION | PASS |

## 4. Reproducibility Checks

| การตรวจ | ผล |
|---|---|
| `py -m pip install -r requirements.txt` | ผ่าน — matplotlib 3.11.2 และ dependency ครบ |
| `py main.py --help` | ผ่าน — มีคำสั่ง `transfer`, `point`, `qpoint`, `design-rs` |
| `py main.py transfer ...` | ผ่าน — สร้างกราฟและตารางตัวอย่าง |
| `py main.py qpoint ...` | ผ่าน — Q-point + region + plot |
| `py main.py design-rs ...` | ผ่าน — RS + Q-point + plot |
| `py -m src point ...` | ผ่าน — module entry point ใช้งานได้ |
| `git status -sb` | `main...origin/main` (clean ณ เวลาตรวจ) |
| `git ls-remote origin main` | SHA ตรงกับ local ก่อนเพิ่ม evidence commit |

## 5. Known Items to Check Before Moodle Submission

1. **Repository visibility** — ณ เวลาตรวจพบว่า repo ตอบ 404 เมื่อเปิดแบบไม่ล็อกอิน และหน้าโปรไฟล์แสดง public repo เพียงตัวเดียว คือ `BJT-DC-Bias-Web-App1` ดังนั้น `jfet-analyzer` เป็น **Private** ต้องเปลี่ยนเป็น Public หรือเพิ่มอาจารย์เป็น Collaborator ก่อนส่ง
2. **Student identity** — README ยังไม่มีชื่อ–รหัสนักศึกษา; หากอาจารย์กำหนดให้ระบุ ควรเพิ่มในหัวข้อ `Author` ก่อนส่ง (จะทำให้ Commit SHA เปลี่ยน)
3. **Moodle** — ยังไม่ได้ส่ง URL + SHA ใน SUT e-Learning
4. **Step 1 process** — ไฟล์ `docs/ideas.md` มีหัวข้อ `Before AI` ครบตามรูปแบบ แต่หลักฐานว่าเป็นแนวคิดที่เขียนก่อนใช้ AI เป็นเรื่องกระบวนการซึ่งตรวจจากไฟล์แทนไม่ได้

## 6. Commands Used for Git Verification

```powershell
git status -sb
git log -1 --format="%H%n%s"
git remote -v
git ls-remote origin main
```

ผล ณ เวลาตรวจ: branch `main` track `origin/main`, remote ชี้ไปที่
`https://github.com/book123zxza777-prog/jfet-analyzer.git` และ SHA remote ตรงกับ local
