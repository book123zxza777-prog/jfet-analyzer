# Lab 05 — Design Document

> **Project:** `jfet-analyzer` — N-channel JFET Self-Bias Design Assistant
> **Scope:** N-channel JFET, DC transfer characteristic and DC self-bias only.

## 1. Problem Statement

ผู้ใช้ออกแบบวงจร Self-Bias ด้วย N-channel JFET และต้องการทราบค่า `RS` ที่ทำให้ได้กระแส `IDQ` ตามเป้าหมาย โดยไม่ต้องลองผิดลองถูกบนวงจรจริง ปัญหาคือสมการ Shockley และสมการ Bias ต้องแก้ร่วมกัน มีรากมากกว่าหนึ่งค่า และคำตอบที่ได้ต้องอยู่ในช่วง `VP ≤ VGS ≤ 0` รวมถึงต้องผ่านเงื่อนไข Saturation `VDS ≥ VGS − VP` ก่อนจึงจะถือว่าใช้แบบจำลองได้

โปรแกรม `jfet-analyzer` จึงรับพารามิเตอร์ของ JFET และวงจร แล้วคำนวณ Transfer Curve, Q-point ปกติ และค่า `RS` ที่ต้องการ พร้อมรายงานสถานะและคำเตือนอย่างตรวจสอบได้

## 2. Users and Use Cases

| ผู้ใช้ | Use case | ผลที่ต้องการ |
|---|---|---|
| นักศึกษาวิศวกรรมไฟฟ้า | ตรวจการบ้าน Self-Bias และดูว่า Q-point อยู่ Saturation หรือไม่ | กราฟ + ค่าคำนวณที่เทียบกับมือได้ |
| ผู้ออกแบบวงจร | เลือก `RS` ให้ได้ `IDQ` เป้าหมายก่อนประกอบวงจร | ค่า `RS` พร้อม Q-point และ Warning |
| ผู้สอน/ผู้ตรวจ | ตรวจว่าโปรแกรมใช้สมการและช่วงค่าถูกต้อง | Validation table ที่รันซ้ำได้ |

## 3. Functional Requirements

| ID | Requirement | Input | Output |
|---|---|---|---|
| **FR-01** | สร้างชุดข้อมูล Transfer Curve ตามสมการ Shockley และประเมิน `ID` ที่ `VGS` เดียวได้ | `IDSS` (mA), `VP` (V), จำนวนจุด หรือ `VGS` เดี่ยว | รายการ `(VGS, ID)` ตั้งแต่ `VGS = VP` ถึง `0 V` หรือค่า `ID` หนึ่งค่า |
| **FR-02** | วาดกราฟ Transfer Curve ที่มีแกนและหน่วยครบ | ชุดข้อมูลจาก FR-01 | ไฟล์ PNG แกน `VGS (V)` และ `ID (mA)` |
| **FR-03** | แก้สมการ Self-Bias ร่วมกับ Shockley Equation และเลือก Physical Root | `VDD`, `RD`, `RS`, `IDSS`, `VP` | `IDQ`, `VGSQ`, `VDSQ`, `VD`, `VS` |
| **FR-04** | คำนวณ `RS` สำหรับ Q-point เป้าหมาย (โหมด Option B) | `VDD`, `RD`, `IDSS`, `VP`, `IDQ` หรือ `VGSQ` เป้าหมาย | `RS` (Ω และ kΩ) พร้อม Q-point ที่ตรวจแล้ว |
| **FR-05** | ตรวจ Operating Region และแสดง Warning | ผลจาก FR-03 หรือ FR-04 | สถานะ `SATURATION` / `OHMIC` / `CUTOFF` / `INVALID` และข้อความเตือน |
| **FR-06** | ปฏิเสธอินพุตที่อยู่นอกขอบเขตแบบจำลอง | ค่าที่ผิด เช่น `VP ≥ 0`, `VGS > 0`, `IDSS ≤ 0` | ข้อความ Error และ Exit code 2 โดยไม่แสดงผลลัพธ์หลอก |

## 4. Non-Functional Requirements

| ID | Requirement | วิธีตรวจ |
|---|---|---|
| **NFR-01** | หน่วยชัดเจนและสอดคล้องทั้งระบบ: อินพุต CLI ใช้ mA และ kΩ, ภายในแปลงเป็น SI (A, Ω, V) ก่อนคำนวณ | ตรวจโค้ด `* 1e-3`, `* 1e3` ที่ขอบ CLI และผลลัพธ์ระบุหน่วยทุกค่า |
| **NFR-02** | โปรแกรมต้องรันได้ด้วย Python Standard Library + `matplotlib` เท่านั้น และรันซ้ำได้ด้วยคำสั่งใน README | รัน `python main.py ...` บนเครื่องใหม่ตาม README |
| **NFR-03** | ค่าที่ได้ต้องอธิบายและตรวจสอบด้วยมือได้ ไม่ใช้ผลจาก AI หรือกราฟเป็นหลักฐานแทนการคำนวณ | `docs/validation.md` มีการแทนสมการและผลรันจริง |
| **NFR-04** | เมื่อแบบจำลองใช้ไม่ได้ ต้องไม่รายงานว่าเป็น Q-point ที่ยืนยันแล้ว | กรณี `VDD = 6 V` ต้องมี Warning และ Status `MODEL NOT APPLICABLE` |

## 5. Acceptance Criteria

| ID | Input / Condition | Expected Behavior |
|---|---|---|
| **AC-01** | `IDSS = 8 mA`, `VP = −4 V`, `VGS = 0 V` | `ID = 8.000 mA` (เท่ากับ `IDSS`) |
| **AC-02** | `IDSS = 8 mA`, `VP = −4 V`, `VGS = VP = −4 V` | `ID = 0 mA` (Cutoff) |
| **AC-03** | `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V` | `ID = 2.000 mA` จากการแทนสมการ Shockley |
| **AC-04** | `VDD = 15 V`, `RD = 2 kΩ`, `RS = 1 kΩ`, `IDSS = 8 mA`, `VP = −4 V` | `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`, Region = `SATURATION` |
| **AC-05** | เปลี่ยนเฉพาะ `VDD = 6 V` จาก AC-04 | ต้องแสดง Warning ว่า `VDS < VGS − VP` และไม่รายงานว่าเป็น Q-point ที่ใช้ได้ |
| **AC-06** | `VP = +2 V` หรือ `VGS > 0 V` | แสดง Error ชัดเจนและ Exit code 2 |
| **AC-07** | `VDD = 15 V`, `RD = 2 kΩ`, `IDSS = 8 mA`, `VP = −4 V`, target `IDQ = 3 mA` | `RS ≈ 0.5168 kΩ` และ Q-point ที่ได้มี `IDQ ≈ 3.000 mA` อยู่ใน `SATURATION` |
| **AC-08** | รัน `transfer` ด้วย `IDSS = 8 mA`, `VP = −4 V` | ไฟล์ `outputs/transfer_curve.png` ถูกสร้างและมีแกน `VGS (V)` / `ID (mA)` |

## 6. Out of Scope

- AC analysis, frequency response และ small-signal model
- P-channel JFET, MOSFET และการวิเคราะห์หลายอุปกรณ์ในวงจรเดียว
- Web UI, Flask, Database, Playwright และ ngspice
- การเลือกค่า `RS` จากค่าความคลาดเคลื่อนของอุปกรณ์จริง (tolerance/ worst-case)
- อุณหภูมิและ Nonlinear Capacitance

## 7. Input / Output Contract

### 7.1 Inputs (CLI)

| ชื่อ | สัญลักษณ์ | หน่วย | ช่วงที่ยอมรับ | หมายเหตุ |
|---|---|---|---|---|
| Saturation current | `IDSS` | mA | `> 0` | ต้องเป็นค่าบวก |
| Pinch-off voltage | `VP` | V | `< 0` | ใช้ `VP = VGS(off)` แบบค่าลบ |
| Gate-source voltage | `VGS` | V | `VP ≤ VGS ≤ 0` | `VGS > 0` ถูกปฏิเสธ |
| Drain supply | `VDD` | V | `> 0` | แหล่งจ่ายไฟ DC |
| Drain resistor | `RD` | kΩ | `> 0` | โหลดที่ Drain |
| Source resistor | `RS` | kΩ | `> 0` | ตัวต้านทาน Self-Bias |
| Target drain current | `IDQ` | mA | `0 < IDQ < IDSS` | ใช้กับ `design-rs` |
| Target gate-source voltage | `VGSQ` | V | `VP < VGSQ < 0` | ใช้กับ `design-rs` |

### 7.2 Outputs

| ชื่อ | หน่วย | รูปแบบ |
|---|---|---|
| Drain current | mA | ทศนิยม 4 ตำแหน่ง |
| `VGSQ`, `VDSQ`, `VD`, `VS` | V | ทศนิยม 4 ตำแหน่ง |
| `RS` | Ω และ kΩ | 2 และ 4 ตำแหน่งตามลำดับ |
| Operating Region | — | `SATURATION`, `OHMIC`, `CUTOFF`, `INVALID` |
| Warning | — | ข้อความระบุเงื่อนไขที่โมเดลใช้ไม่ได้ |
| Plot | — | PNG ขนาด 150 dpi พร้อมแกนและหน่วย |

### 7.3 Unit Policy

- อินพุตจากผู้ใช้ใช้ **mA และ kΩ** เพราะอ่านง่ายสำหรับงานอิเล็กทรอนิกส์
- จุดเชื่อมต่อเดียวที่ทำการแปลงคือ `src/cli.py`: `mA * 1e-3` และ `kΩ * 1e3`
- โมเดลภายในทั้งหมดใช้ **SI: A, Ω, V** เพื่อป้องกันการนำ mA ไปคูณกับ Ω โดยตรง
- ผลลัพธ์แปลงกลับเป็น mA/V ที่ชั้นแสดงผลเท่านั้น

## 8. Architecture / Data Flow

```mermaid
flowchart LR
    A["User Inputs<br/>IDSS, VP, VDD, RD<br/>RS or target ID/VGS"] --> B["Validate<br/>units, ranges, model scope"]
    B --> C["Transfer Model<br/>ID = IDSS(1 - VGS/VP)^2"]
    B --> D["Self-Bias Solver<br/>bisection on physical root"]
    B --> E["RS Designer<br/>target ID/VGS -> RS"]
    E --> D
    C --> F["Transfer Table + Plot"]
    D --> G["Q-Point<br/>IDQ, VGSQ, VDSQ"]
    G --> H["Region Check<br/>VDS >= VGS - VP"]
    H --> I["Result + Warning<br/>SATURATION / OHMIC / INVALID"]
    F --> J["outputs/*.png<br/>CLI report"]
    I --> J
```

**Data flow (อ่านแบบข้อความ):**

```text
Input (mA, kΩ, V)
   -> Validate (ModelInputError ถ้าผิด)
   -> แปลงหน่วยเป็น SI
   -> Transfer Model (ID จาก VGS)
   -> Self-Bias Solver (Bisection) หรือ RS Designer
   -> Region Check (VDS เทียบ VGS - VP)
   -> CLI Report + PNG
```

### 8.1 Module Responsibilities

| ไฟล์ | หน้าที่ | รับอะไร | คืนอะไร |
|---|---|---|---|
| `src/jfet_model.py` | Validate พารามิเตอร์และคำนวณ Transfer Current / Curve | `IDSS` (A), `VP` (V), `VGS` (V) | `ID` (A) หรือรายการ `TransferSample` |
| `src/self_bias.py` | แก้ Self-Bias ด้วย Bisection, คำนวณ Q-point, จำแนก Region | `VDD`, `RD`, `RS` (SI), `IDSS`, `VP` | `QPoint` พร้อม Warning |
| `src/design_rs.py` | คำนวณ `RS` จากเป้าหมาย `IDQ` หรือ `VGSQ` และตรวจผลด้วย Solver | `VDD`, `RD`, `IDSS`, `VP`, target | `DesignResult` (RS + QPoint) |
| `src/cli.py` | Parse arguments, แปลงหน่วย, พิมพ์รายงาน, สร้างกราฟ | คำสั่ง CLI | ข้อความ + ไฟล์ PNG |
| `main.py` | Entry point | คำสั่ง CLI | Exit code |

## 9. Error Handling Policy

| สถานการณ์ | การจัดการ |
|---|---|
| `IDSS ≤ 0` หรือ `VP ≥ 0` | `ModelInputError` → `ERROR: ...` → Exit code 2 |
| `VGS > 0` | `ModelInputError` → ไม่ใช้สมการ Shockley ต่อ |
| `VGS ≤ VP` | คืน `ID = 0` (Cutoff) |
| `VDS < VGS − VP` | คำนวณ Q-point ได้ แต่รายงาน Region `OHMIC` + Warning + `MODEL NOT APPLICABLE` |
| `VDS < 0` | Region `INVALID` + Warning ว่าไม่ใช่คำตอบทางฟิสิกส์ |
| Target `ID` หรือ `VGS` อยู่นอกช่วง | `ModelInputError` ก่อนเริ่มคำนวณ |

## 10. Design Decisions

1. **แยก Transfer Model ออกจาก Self-Bias Solver** เพื่อให้ทดสอบ Transfer Curve ได้ก่อน แล้วจึงเพิ่มการแก้สมการร่วมกัน ลดความเสี่ยงที่กราฟกับ Q-point ใช้สมการไม่ตรงกัน
2. **ใช้ Bisection กับ Bracket ทางฟิสิกส์ `[0, min(IDSS, |VP|/RS)]`** แทนการแก้ Quadratic แล้วเลือก Identifier ทีหลัง เพราะ Bracket รับประกันว่ารากที่ได้มี `VGS ≥ VP` และไม่ติดรากที่สองซึ่งอยู่ใต้ Cutoff
3. **ใช้ SI ภายในโมเดล** เพื่อไม่ให้เกิดการคูณ mA กับ kΩ ปนกัน การแปลงหน่วยอยู่ที่ขอบ CLI จุดเดียว
4. **Warning ไม่ใช่ Exception เมื่อ Q-point อยู่นอก Saturation** เพราะสมการยังหาคำตอบได้ แต่คำตอบนั้นไม่ควรถูกอ้างว่าเป็น Q-point ที่แบบจำลองครอบคลุม ผู้ใช้ยังต้องเห็นค่าที่คำนวณได้เพื่อวินิจฉัยวงจร
5. **โหมด `design-rs` ตรวจผลด้วย `solve_self_bias` ตัวเดียวกับโหมด `qpoint`** เพื่อยืนยันว่า `RS` ที่คำนวณได้ทำให้เกิด Q-point ตามเป้าหมายจริง ไม่ใช่แค่คำนวณสูตรเดียวแล้วจบ

## 11. Design Approval

**Design reviewed and approved by me.**

เหตุผล: โครงสร้างแยก Validation, Transfer Model, Self-Bias Solver และ RS Designer ตรงกับ Data Flow ที่ต้องการ ทำให้แต่ละโมดูลรับผิดชอบชัดเจน ตรวจสอบด้วยมือได้ และไม่เพิ่ม Dependency ที่อยู่นอก Scope ของ Lab 5
