# Gemini AirIO v2.0 — Schematic Review (2026-12-20)

Method: the netlist was taken from the pad nets in `gemini-airio.kicad_pcb` (synced to the schematic in commit `78f270b`) and every IC pin was checked against the datasheets in `datasheets/`. ERC passing does not catch these, because they are wrong connections, not unconnected pins.

## Must fix before ordering

| # | Where | Problem | Fix |
|---|---|---|---|
| 1 | `U1` BQ24074 pin 1 (TS) | TS is tied to `VSYS` (~4.4 V). TS expects a 10 kΩ NTC or a 10 kΩ fixed resistor to VSS. At 4.4 V the charger sees a TS fault and **will not charge**. | Add 10 kΩ from TS to GND (or the pack NTC); remove the VSYS connection. |
| 2 | `U1` pin 16 (ISET) | ISET is on the same net as CHG (pin 9), the amber LED cathode and nRF `P0.12`. When CHG pulls low it shorts ISET to ground (unlimited charge-current request); when it releases, R4 is the only ISET load. | Give ISET its own net with only R4 (1.1 kΩ → ~810 mA) to GND. Keep CHG → D4/R7 and the MCU. |
| 3 | `U1` pin 15 (ITERM) | ITERM is tied to `VSYS`. It should be a 0–15 kΩ resistor to VSS or left open (10 % default). R6 (2.2 kΩ) is instead a 2 mA dead load from VSYS to GND, permanently draining the battery. | Move R6 to ITERM → GND (2.2 kΩ ≈ 6.6 % ITERM) or delete R6 and leave ITERM open. |
| 4 | `D6` status LED | Both D6 pads are on `LED_STAT`; the LED is shorted and never lights. R22 goes straight from `LED_STAT` to GND. | `P1.15 → R22 → D6 anode`, `D6 cathode → GND` (or the reverse for active-low). |
| 5 | `U13` BGS12WN6 RF switch | Truth table: CTRL=0 → RFIN–RF1, CTRL=1 → RFIN–RF2. SX1262 DIO2 is **high during TX**. RF2 goes to `FL1 SW_RFI` (RX) and RF1 to `FL1 SW_RFO` (TX), so the antenna is on the RX port while transmitting and on the TX port while receiving. | Swap the RF1/RF2 connections (C39 ↔ C40 nets). |
| 6 | `U11` MAX-M10S V_BCKP | V_BCKP comes from `+BATT` through BAT54 (D7). A full LiPo gives ~3.9–4.0 V at backup current; V_BCKP absolute max is **3.6 V**. | Feed V_BCKP from a nano-power 3.3 V LDO on +BATT (e.g. XC6206P332MR, LCSC C5446, 1 µA Iq), or from +3V3 through D7 if hot start only matters when the unit is on. |
| 7 | `U1` EN1/EN2 + solar | EN2=1/EN1=0 selects ILIM mode. The datasheet's VIN‑DPM (4.5 V input regulation) is only active when **EN2 = LO**. In ILIM mode a solar panel will be dragged down to its collapse point, so the "VIN-DPM solar tracking" in the README does not happen. | Either tie EN2=LO/EN1=HI (USB500 mode, VIN‑DPM on, 500 mA max) or put EN1/EN2 on spare nRF GPIOs (P1.01/P1.11 are free) so firmware picks ILIM for USB and USB500 for solar. |

## Should fix

- **32.768 kHz load caps (C14/C15)**: Y1 is the 12.5 pF FC‑135 (`Q13FC13500004`). 12 pF caps suit a 9 pF crystal (Nordic reference). With 12.5 pF use ~20–22 pF (C105620, 22 pF C0G 0603), or switch to the 9 pF FC‑135 (currently out of stock at LCSC).
- **TPS63031 inductor (L1)**: datasheet specifies 1.5 µH; L1 is 2.2 µH and the BOM text cites LQM21PN (0805, ~0.8 A). Use Murata DFE252012F‑1R5M (C909806, 2.7 A) in the existing 1008 footprint.
- **MBR120 vs ILIM**: R5 sets 1.41 A input limit but D1/D2/D8 are 1 A Schottkys. Lower ILIM (R5 ≥ 1.6 kΩ → < 1 A) or use 2 A diodes.
- **Charge current**: 810 mA is > 1C for a 44 × 28 mm pouch (typically 300–500 mAh). Consider R4 ≈ 2.2–3 kΩ (300–400 mA).
- **Y2 TCXO footprint**: the footprint is a 6‑pad Kyocera 2520 (VCC pad 6, OUT pad 4). LCSC‑stocked 1.8 V 32 MHz TCXOs (Epson TG2520SMN, C7527388) are 4‑pad (1 NC, 2 GND, 3 OUT, 4 VCC). Pick the exact part and match the footprint.
- **AP9101CK6 (U2)**: datasheet says *Not Recommended for New Design* and every variant is out of stock at LCSC. DW01A (C351410) is pin‑compatible (OD, CS, OC, TD, VCC, GND). Also R9 = 100 Ω is below the recommended 330–470 Ω.
- **BQ27441 (U3)**: 0 in stock at LCSC. Connections are correct (high‑side 10 mΩ, SRP on pack side, SRN on system side). If LCSC is the only source, MAX17048 (C2682616) needs no shunt but is a footprint change.
- **0900FM15K0039 (FL1)**: 0 in stock at LCSC and it is a silver‑lead part with storage limits. Buy elsewhere or use Semtech's discrete match.
- **R3 (10 kΩ VSYS→GND)**: labelled "VIN‑DPM or pull resistor", but the BQ24074 has no such pin. It is a 0.44 mA constant drain; remove it.
- **MAX-M10S VIO_SEL (pin 15)**: tied to VCC_GPS. Datasheet says *leave open* for 3.3 V V_IO. Leave it unconnected.
- **Back‑powering**: GPS UART/RESET and microSD SPI lines are driven by the nRF while Q4/Q3 have the rail off. Set those GPIOs to input/disconnected before cutting power (firmware note), and add a 10–47 kΩ pull‑up on SD CS and SD_DET (or enable nRF pull‑ups).
- **PAM8302 decoupling**: C17 (described as the amp's 100 nF) is on +3V3; the amp's +5V pin only has C18 10 µF. Move C17 to +5V at U7 pin 6.

## Minor / documentation

- `BAT54` with a SOD‑123 footprint: the LCSC BAT54 parts are SOT‑23. B5819W (C8598) fits SOD‑123 if a diode stays.
- `C35` description says 0402, footprint is 0603.
- USB 27 Ω series resistors (R16/R17) aren't in Nordic's reference; harmless, but can be 0 Ω.
- `nRF52840` P0.18 is used as the reset pin: firmware must set `UICR.PSELRESET`.
- Several files in `datasheets/` are the wrong document: `Epson_FC-135.pdf` (Si510 XO), `Hirose_DM3.pdf` (Vishay TSOP IR receiver), `CK_JS_Slide.pdf` (KEMET tantalum), `PKLCS1212E4001.pdf` (Si6926 MOSFET), `Abracon_ABM12W_32MHz.pdf` (1612 crystal, not the 2016 CX2016DB), `Murata_DFE2520_Inductor.pdf` (LQM32PN). `PRTR5V0U2X.pdf`, `Amphenol_F32Q.pdf` and `JST_PH.pdf` have no extractable text. AE2's BOM datasheet link points at the MAX‑M10S sheet.
- `J5` ST7305 FPC pinout still needs checking against the actual B50B glass datasheet (README already flags this).

## Checked and OK

nRF52840 supply/DEC/DC‑DC (normal‑voltage mode, VDDH=VDD, DCCH open, 10 µH + 15 nH), SX1262 pinout incl. VDD_IN on VBAT, DC‑DC (15 µH, 470 nF VREG), TCXO on DIO3; ISM330DHCX / MS5611 SPI and LIS3MDL I²C strapping; TPS63031 fixed‑output pins and power‑save; MCP1640B divider (5.03 V); BQ27441 sense wiring; AP9101C/DW01A + dual FET orientation; USB‑C CC 5.1 kΩ pull‑downs; SWD header pinout; MOSFET load‑switch pinouts.
