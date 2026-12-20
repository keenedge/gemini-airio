# Gemini AirIO v2.0 — Schematic Review (2026-12-20)

**Revision reviewed:** branch `power-protection-charger-control` as it is in the working copy (commit `09f68c8` plus local, unsaved-to-git edits; PCB saved 2026-12-20 ~05:50). An earlier version of this file reviewed `main` (`78f270b`); all seven must-fix items found there are already fixed on this branch (see the end of this file).

Method: the netlist was taken from the pad nets in `gemini-airio.kicad_pcb`, schematic pin connectivity was traced from the `.kicad_sch` files, and every IC pin was checked against the datasheets in `datasheets/`.

## Must fix before ordering

| # | Where | Problem | Fix |
|---|---|---|---|
| 1 | `C2` 47 µF VSYS bulk cap, Power sheet at (273.05, 62.23) | Pin 1 is not connected to anything (`unconnected-(C2-Pad1)` in the PCB; nothing ends on pin 1 at (273.05, 58.42) in the schematic). Pin 2 is on GND. VSYS has no bulk capacitance, so TPS63031 start-up and PAM8904 load steps can trip the BQ24074 into its short-circuit/supplement behaviour. The pushed commit `09f68c8` does not have this, so it looks like a wire lost during a recent edit. | Reconnect C2 pin 1 to `VSYS`. |
| 2 | `J3` LiPo header, Power sheet at (330.2, 162.56) | Wiring is pin 1 = `BAT_PACK`, **pin 2 = `U1_TS` (NTC)**, **pin 3 = GND**. The BOM/symbol description says 1 = BAT+, 2 = GND, 3 = NTC. A pack wired to the description puts its negative lead on TS and its NTC on GND: no charging (TS fault) and the board's GND is floating relative to the pack except through the NTC. | Pick one order and make wiring, description and silkscreen agree. Most 3-wire 1S packs are `+ / NTC / −` or `+ / − / NTC`; check the pack you will buy. |

## Firmware / bring-up notes (no hardware change)

- **No battery protection IC.** The pack must have its own PCM. Firmware should also enforce an undervoltage cut-off from `BAT_ADC` (AIN4).
- **BAT_ADC source impedance** is 500 kΩ (R41/R42 1 MΩ/1 MΩ, C69 100 nF). Use SAADC acquisition time ≥ 40 µs, or rely on C69 and sample slowly.
- **LCD_RST on P0.09 (NFC1).** Set UICR `NFCPINS` to GPIO mode, otherwise P0.09/P0.10 are NFC pads and leak. Drive P0.10 to the same level as P0.09 to avoid the NFC-pin leakage path.
- **Reset on P0.18** needs UICR `PSELRESET[0..1]` programmed, or SW2 does nothing.
- **U13 BGS12WN6 VDD from GPIO P1.03** while SX1262 DIO2 drives CTRL: power U13 before the radio starts DIO2 switching, and keep DIO2 low (or the radio in sleep) while U13 is off to avoid back-powering through CTRL.
- **Y2 TCXO from DIO3:** call `SetDIO3AsTcxoCtrl(1.8 V, …)` before calibration. The substitute in `bom_priced.csv` is a 1.8 V part.
- **No power switch:** U4 EN is tied to VSYS, so the board is always on when a battery or USB is present. Fine if intended; shipping-mode is only by unplugging the pack.

## BOM description fixes (cosmetic)

- `C1` description says 10 µF; value/MPN is 4.7 µF/16 V.
- `C55` description says pin 19; it sits on pin 21.
- `R5` description describes ILIM mode, but EN1/EN2 select USB500, so R5 only sets the ceiling if firmware later switches mode.
- `C35` description says 0402; footprint is 0603.
- `D7`, `D9` BAT54ZFILM is not stocked at LCSC; `bom_priced.csv` uses an SOD-123 BAT54W instead.

## LCSC sourcing (from `bom_priced.csv`, checked 2026-12-20)

Totals: **~$86.78 for one board** (LCSC minimum order quantities, e.g. 100 pcs per resistor, inflate this) and **~$535 for 10 boards (~$54/board)**. Excludes shipping, tax, PCB, display glass, LiPo and solar panels.

Out of stock or not listed, with the substitute used:

| Ref | Designed part | Substitute (LCSC) | Note |
|---|---|---|---|
| FL1 | Johanson 0900FM15K0039001E | none | 0 stock; buy from DigiKey/Mouser |
| Y1 | Epson FC-135 32.7680KA-AC0 | Epson Q13FC13500003 (C99010) | Same FC-135 9 pF, Epson order code |
| Y2 | Epson TG2520SMN 32.0000M-ECGNNM0 | Epson X1G0054210205 (C7527388) | Epson TG2520 32 MHz 1.8 V order code; confirm ±0.5 ppm, clipped sine |
| Y3 | Epson FA-128 32.0000MF10Z-AJ3 | NDK NX2016SA 32 MHz 8 pF (C5441424) | Nordic reference crystal; cheaper YXC X201632MKB4SI (C718072) |
| J1 | GCT USB4105-GF-A | USB4105-GF-A-060 (C3025063) | Same family; confirm footprint |
| SW2–SW6 | C&K PTS636 SM25 | PTS636 SM43 (C2801245) | 4.3 mm instead of 2.5 mm actuator |
| D7, D9 | ST BAT54ZFILM | R+O BAT54W SOD-123 (C7502705) | Check cathode band |
| L3 | VLS252012HBU-150M | Murata LQH2HPN150MGRL (C1333227) | 560 mA rating; check PAM8904 peak current |
| C14, C15 | GRM1885C1H120JA01D | Samsung CL10C120JB8NNNC (C38523) | |
| C38, C50/51, C53, C60 | Murata GRM1555 C0G | FH 0402 C0G | RF match parts: FH is ±0.25 pF vs Murata ±0.1 pF |
| C71 | GRM21BR61A226ME51L | Samsung CL21A226MAQNNNE (C45783) | |
| C75 | GRM21BR71E225KA73L | Samsung CL21A225KAFNNNE (C87994) | X5R instead of X7R |

Low stock: `L7` LQW15AN4N7B80D (C417136) has 40 pcs, enough for ~40 boards.

## Already fixed on this branch (findings from the `main` review)

TS on its own net (R3/RT1 DNP + pack NTC); ISET R4 1.8 kΩ (~490 mA) on its own net; ITERM R6 2.7 kΩ; EN2 = GND, EN1 = +3V3 (USB500, VIN-DPM active for solar); CE on P1.01 with R43 pull-down; PGOOD on P1.11 with R44 pull-up; CHG to the LED on VBUS via R7 and to P1.04 through D9; D6 wired correctly; BGS12WN6 RF2 = TX, RF1 = RX, R35/C66 on CTRL; MAX-M10S V_BCKP from +3V3 via D7; VIO_SEL open; Y1 9 pF with 12 pF caps; L1 1.5 µH; Y2 4-pad TG2520 footprint with VCC on DIO3; Y3 FA-128 8 pF; BQ27441/AP9101 removed in favour of the BAT_ADC divider; microSD replaced by W25Q128 (CS/WP/HOLD pull-ups present); MCP1640/PAM8302 replaced by PAM8904 (pinout matches the datasheet); Q5 AO3401A reverse-battery FET oriented correctly; D10 SMF5.0A TVS on VBUS; J5 pinout matches the Osptek YDP290H001 datasheet.
