# Verification Evidence

โฟลเดอร์นี้เก็บหลักฐานการตรวจสอบที่รันจริงสำหรับ Lab 05

| ไฟล์ | เนื้อหา |
|---|---|
| [`cli_runs.txt`](cli_runs.txt) | คำสั่ง, exit code, stdout และ stderr ของทุกกรณี J1–J6 และ D1–D2 จากการรันจริง |
| [`audit_checklist.md`](audit_checklist.md) | Checklist เทียบกับสิ่งที่ใบงานกำหนด และผลตรวจไฟล์/คำสั่ง/Git |
| [`../../outputs/transfer_curve.png`](../../outputs/transfer_curve.png) | กราฟ Transfer Characteristic จากสมการ Shockley |
| [`../../outputs/qpoint.png`](../../outputs/qpoint.png) | กราฟ Self-Bias Q-point กรณีปกติ (SATURATION) |
| [`../../outputs/qpoint_warning.png`](../../outputs/qpoint_warning.png) | กรณี `VDD = 6 V` ที่ต้องแสดง warning (OHMIC) |
| [`../../outputs/design_rs.png`](../../outputs/design_rs.png) | ผลออกแบบ `RS` สำหรับ target `IDQ = 3 mA` |
| [`../../outputs/design_rs_vgs.png`](../../outputs/design_rs_vgs.png) | ผลออกแบบ `RS` สำหรับ target `VGSQ = −1.5 V` |

## Reproduce

รันจากโฟลเดอร์โปรเจกต์:

```powershell
py scripts/capture_evidence.py
```

สคริปต์จะรันทุก case ใหม่และเขียนทับ `docs/evidence/cli_runs.txt` ด้วยผลลัพธ์จริง

## Key Plots

![Transfer curve](../../outputs/transfer_curve.png)

![Self-bias Q-point](../../outputs/qpoint.png)
