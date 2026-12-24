# Gemini AirIO v2.0 — Paraglider Vario Hardware Design (KiCad 10)

An open-hardware paraglider variometer and flight instrument designed in **KiCad 10.0.7**, built around a **Heltec `HT-N5262M-HF` module (`nRF52840` + `SX1262`)**, a centered **2.9" `ST7305` reflective SPI LCD (`B50B`) via 24-pin 0.5 mm FPC**, 4-layer RF + signal/GND/power/mixed PCB stackup, barometric + 9-DOF IMU fusion, USB-C 1S LiPo power, multi-constellation GNSS (`U.FL`), and an 868/915 MHz FLARM/FANET radio inside the module (IPEX).

> **Schematic and PCB are out of step.** The schematic now uses the Heltec `HT-N5262M` module. `gemini-airio.kicad_pcb`, the STEP file, the renders and the physical layout section below still show the earlier bare `nRF52840` + `SX1262` board. `U6` now has its footprint (`airio_local:HT-N5262M`, taken from Heltec's official library), so the next step is *Update PCB from Schematic*. The solar wings, solar parts, 2-pin `J3` and the new `RT1` thermal island are already applied to the PCB (see *Battery & thermistor* below).

## Physical Stackup & Mechanical Layout (`135.0 × 54.0 mm` Compact Landscape Panel / `91.0 × 54.0 mm` Main Board)

- **Solar removed:** the two detachable solar wings, their breakaway slots and mouse bites are gone; the board is now the `91.0 × 54.0 mm` main board alone (`x = 72..163 mm` in board coordinates).
- **1.0 cm Buffers (`22..32 mm` & `103..113 mm`)**:
  - Dedicated `10.0 mm` structural buffer between each mouse-bite line and the centered screen edge, housing all **4× M2.5 mounting holes (`H1–H4`)** centered at `x = 27.0 / 108.0 mm`, `y = 6.0 / 48.0 mm` (`81.0 × 42.0 mm` hole pattern).
- **Top Exposed Edge (`F.Cu` — Antennas Only, `y = 0..11.4 mm`)**:
  - `2450AT18A100` BLE chip antenna (`AE1`, all-layer copper keepout underneath) + harmonic match (`L8`, `C53`, `L7`, `C52`); Pulse `W3011` onboard 1575.42 MHz GPS ceramic chip antenna (`AE2`, all-layer keepout underneath) + 0402 Pi match (`C59`, `L9`, `C60`) & 0 Ω path selector (`R31` populated default for `AE2`, `R32` DNP for optional `U.FL` `J7`); and FLARM/LoRa `U.FL` (`J8`).
- **Bottom Exposed Edge (`F.Cu` — Controls & USB-C, `y = 42.6..54.0 mm`)**:
  - 4 glove-friendly through-hole tactile buttons (`SW3–SW6`, APEM `MJTP1250`, 6 × 3.5 mm, 5.0 mm actuator, mounted on the front) flanking centered USB-C (`J1`), ESD diode (`D3`), USB-only charge LED (`D4` amber), and status LED (`D6` blue) with adjacent passives (`R1/R2`, `R7/R22`).
- **Centered Landscape Display & Under-Screen Zone (`32.025..102.975 × 11.45..42.55 mm`)**:
  - `B50B` 2.9" `ST7305` reflective LCD (`70.95 × 31.10 mm` landscape) driven via 24-pin 0.5 mm FPC (`J5`, Amphenol `F32Q`) at the screen's left edge.
  - **All electronics sit under the screen**: RF ICs (`MAX-M10S` `U11`, `SX1262` `U12`, `0900FM15K0039` `FL1`, `BGS12WN6E6327` `U13`, `32 MHz` TCXO `Y2`), bare `nRF52840` (`U6`), crystal (`Y3`; `Y1` removed, LF clock from the internal RC), I²C GPIO expander (`U15`, parked off-board until placed), sensors (`U8–U10`), simplified power/charger/regulator (`U1` `BQ24074`, `U4` `TPS63031`, `L1`, `D9` blocking diode, `R41/R42/C69` battery ADC divider, `Q5` reverse-battery P-FET, `D10` VBUS TVS, `R43`/`R44` CE/PGOOD resistors), audio (`U7`, `BZ1`), load switch (`Q4`, `D7`), 16 MB SPI NOR flash (`U14`), SWD (`J4`, right-angle THT 2x05 1.27 mm on the front, pins pointing at the bottom edge and ending inside it), bottom right-angle (side-entry) through-hole JST-PH connectors (`J3` `S2B-PH-K-S`, opening along the long edge toward the battery), back-mounted right-angle (side-press) through-hole reset switch (`SW2`, now a power-cycle reset on `U4` `EN`, C&K `PTS645VL39-2 LFS`, at the bottom edge with its actuator pointing out past the edge; `J4` was shifted 2.3 mm left to make room), onboard 0603 battery thermistor (`RT1`, `F.Cu` on a thermal island above the pouch: `airio_local:NTC_0603_ThermalIsland`), and the `44 × 28 mm` 1S LiPo pouch on `B.Cu`.
- **4-Layer Stackup (Main Board Only, `x = 23.4..111.6 mm`)**:
  - `F.Cu` (Signal + 50 Ω RF + `GND` pour, held 0.6 mm off the RF lines and voided under `AE1` & `AE2`) → `In1.Cu` (`GND` plane, voided under `AE1` & `AE2`) → `In2.Cu` (`+3V3` plane) → `B.Cu` (Mixed `GND` pour + bottom routing).

## System Architecture

| Subsystem | Sheet | Key Components | Highlights |
| :--- | :--- | :--- | :--- |
| **MCU, BLE & Radio** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | Heltec `HT-N5262M-HF` (`U6`) | 30 × 20 × 3.2 mm, 54-pad castellated module with `nRF52840`, `SX1262`, 32 MHz and 32.768 kHz crystals, TCXO, DC/DC and RF matching. `VDD` from `+3V3` (`C32` 10 µF, `C11` 4.7 µF, `C12`/`C43` 100 nF), `VUSB` from `VBUS`, native USB-FS (`0 Ω` jumpers `R16`/`R17`), 10-pin right-angle SWD (`J4`). **Antennas:** pads 2 (`ANT_LoRa`) and 29 (`ANT_BT`) are not connected inside the module as shipped (series resistors NC), so BLE and LoRa antennas both plug into the module's IPEX1.0 sockets. **Footprint:** project-local `airio_local:HT-N5262M`, with pad positions and 0.9 × 1.75 mm pads copied from Heltec's official `HeltecModule.PcbLib`; pad centres sit on the module edge, so the pads reach 0.875 mm past the 30 × 20 mm outline. Simplified 3D model `3dmodels/HT-N5262M.wrl`. Every control and UI line goes straight to a module pin; there is no GPIO expander. One radio for FANET (LoRa) and FLARM / OGN / ADS-L (GFSK), time-shared in firmware |
| **Display** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | `B50B` 2.9" `ST7305` Reflective LCD (`J5` 24-pin 0.5 mm FPC) | **3.3 V native** 4-wire SPI on the shared fast bus (`SPIM3`: `SPI_SCK`/`SPI_MOSI`/`SPI_MISO`, shared with the `U14` flash), zero backlight, sunlight-readable reflective TFT, `DC` (P0.06) and `CS` (P0.08) from the nRF, `RST` on P0.30 (`LCD_RST`, `R60` 100 kΩ pull-down holds the panel in reset until firmware drives it high), `TE` (`J5` pin 9) unconnected (no tear sync; the reflective panel refreshes slowly). Fixes a bug on the previous `main`: `LCD_MOSI` went to `J5` pin 20 (VIV) instead of pin 14. Plus `C54–C58` `1 µF/25 V` caps |
| **Vario Audio** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | `PAM8904JER` (`U7`, U-QFN3030-16) + `PKLCS1212E` (`BZ1`) | Piezo sounder driver with built-in charge pump, powered from `+3V3`: `EN2` tied high, `AUDIO_BOOST` (P0.28) on `EN1` picks 3x (high, ~9–9.9 V rail, ~18–20 Vpp differential, about +8 dB over the old ±VSYS drive, more at low battery) or 1x (low, ~6.6 Vpp, quiet mode). `AUDIO_PWM` (P0.13, `PWM0`) square wave goes straight to `DIN`; `R18` 100 kΩ pull-down holds it in shutdown during nRF reset. The chip wakes on DIN edges (~0.3 ms) and drops to standby ~42 ms after DIN stops, so no enable sequencing or anti-pop RC is needed. `C74` 2.2 µF CIN, `C75` 2.2 µF/25 V COUT, `C76`/`C77` 1 µF flying caps, `R20` 100 Ω series. ~8 mA from `+3V3` while beeping in 3x. The PAM8904 is rated for ≤15 nF at 4 kHz and `BZ1` is ~19.5 nF: keep vario tones ≤ ~3 kHz (load current scales with C × f), and bench-check the 4 kHz case. The exposed pad is not assigned in the datasheet and is left unconnected |
| **Storage & UI** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | Winbond `W25Q128JVSIQ` (`U14`, SOIC-8 208 mil) + `SW3–SW6` + `D6` | 16 MB SPI NOR flash for IGC logging (~120 flight hours at 1 Hz) on the shared fast `SPIM3` bus (`SPI_*`, with the LCD; `FLASH_CS` on P0.07), standard single-bit SPI; `C73` 100 nF at pin 8; `10 kΩ` pull-ups on `/CS` (`R51`), `/WP`-IO2 (`R52`) and `/HOLD`-IO3 (`R53`) because the IQ part ships with QE=1. No power gate: firmware puts it in Deep Power-Down (B9h, ~1 µA) when idle. Logs come off over USB (MSC) or BLE; use littlefs (or FAT behind USB MSC). 32-bit+ addressing not needed (128 Mbit). 4 bottom-edge tactile buttons on P1.01 (`BTN_UP`), P1.02 (`BTN_DN`), P1.03 (`BTN_OK`) and P1.05 (`BTN_BACK`), active low, using the nRF internal pull-ups; `D6` status LED on P1.07 (`LED_STAT`) |
| **Baro + 9-DOF IMU** | [sensors.kicad_sch](sensors.kicad_sch) | `MS5611-01BA` (`U8`), `ISM330DHCX` (`U9`), `LIS3MDL` (`U10`) | **Barometer alone on its own SPI bus** (`SPIM2`: `SENS_SCK`/`SENS_MOSI`/`SENS_MISO`, so nothing else talks on its pins during a conversion, as the MS5611 datasheet recommends; `33 Ω` `R27` on `MS5611` SDO, `R49` 100 kΩ `BARO_CS` pull-up, `R50` 10 Ω + `C72` 1 µF + `C22` 100 nF filter on `BARO_VDD`). **IMU and magnetometer on I²C** (`TWIM0`; `R23`/`R24` 4.7 kΩ pull-ups): `ISM330DHCX` in I²C mode (`CS` tied to `+3V3`, `SDO/SA0` to GND through `R62` 10 kΩ → address `0x6A`), `LIS3MDL` at `0x1C`. `ISM330DHCX` `INT1` → `IMU_INT1` (P1.04) for wake-on-motion (`INT2_on_INT1`); `INT2` and `LIS3MDL` `DRDY`/`INT` stay unconnected: poll the magnetometer and read the IMU FIFO. Layout and firmware notes: [#2](https://github.com/keenedge/gemini-airio/issues/2), [#3](https://github.com/keenedge/gemini-airio/issues/3), [#4](https://github.com/keenedge/gemini-airio/issues/4) |
| **GNSS** | [gnss.kicad_sch](gnss.kicad_sch) | u-blox `MAX-M10S` (`U11`), Pulse `W3011` (`AE2`) + optional `U.FL` (`J7`) | Onboard GPS chip antenna (`AE2`) + Pi match (`C59` DNP/`L9` 0 Ω/`C60` 1.8 pF) default via `R31` (`R32` DNP switches to external `U.FL` `J7`), 1 PPS (`GPS_PPS`, P1.10), UART on P1.15 (`GPS_RX_MCU`) / P1.13 (`GPS_TX_MCU`), power-gated `VCC` (`Q4`, `GPS_PWR_EN` on P1.12; `GPS_RST` on P1.14) + `+3V3` `BAT54ZFILM` (`D7`) `V_BCKP` |
| **Power & LiPo** | [power.kicad_sch](power.kicad_sch) | USB-C (`J1`), Protected LiPo 2-pin JST-PH (`J3`: BAT+ / GND), onboard 0603 NTC (`RT1`, always fitted), `BQ24074RGT` (`U1`), `TPS63031DSK` (`U4`), `D9` (`BAT54ZFILM`) | `VBUS` feeds `BQ24074` `IN` directly (the solar OR-ing diodes `D1`/`D2`/`D8` are gone; the charger's own input FET blocks reverse current), `BQ24074` hard-wired to USB500 mode (`EN2` = GND, `EN1` = +3V3: ≤ 475 mA input limit, fixed ~4.5 V VIN-DPM; `R5` stays because the datasheet says an open ILIM disables charging), ~494 mA `ISET`, `TS` on the onboard `RT1` only (Murata `NCP18XH103F03RB`, 10 kΩ B3380 0603; the TS pin sources its own ~75 µA, so there is no bias resistor), `CE`, `PGOOD` and `STAT` to the nRF (`CHG_CE` P0.02 with `R43` 100 kΩ pull-down, `CHG_PGOOD` P0.29 with `R44` 100 kΩ pull-up, `CHG_STAT` P0.31 with `R59` 100 kΩ pull-up), `Q5` `AO3401A` reverse-battery P-FET between `J3` and `BAT`, `D10` `SMF5.0A` VBUS TVS, `1 MΩ`/`1 MΩ` + `100 nF` battery ADC divider (`R41`/`R42`/`C69`), always-enabled 3.3 V buck-boost (`L1` `DFE252012F-1R5M` 1.5 µH, `C8` 0603 + `C71` 0805 2×22 µF on `VOUT`, `U4.EN` pulled to `VSYS` by `R61` 100 kΩ; `SW2` pulls `EN` low, so holding it ~1 s power-cycles `+3V3` and resets the whole board; software `System OFF` with wake from `SW3–SW6`), and USB-only `D4` `CHG_AMBER` on `VBUS` (`D9` isolates `CHG_STAT`) |

## Heltec `HT-N5262M` (`U6`) Pin Mapping

Pad numbers checked against the Heltec datasheet V1.0, schematic and pin-map picture. Four nets moved because the module uses their old GPIO for its own radio.

| Pad | GPIO | Net | Function |
| :--- | :--- | :--- | :--- |
| 50 | `P0.26` | `SPI_MISO` | Shared fast bus (`SPIM3`) MISO: `U14` flash |
| 54 | `P1.09` | `SPI_SCK` | Shared fast bus SCK: `J5` pin 13, `U14` |
| 52 | `P0.12` | `SPI_MOSI` | Shared fast bus MOSI: `J5` pin 14, `U14` |
| 51 | `P0.06` | `LCD_DC` | `J5` pin 11 |
| 53 | `P0.08` | `LCD_CS` | `J5` pin 12 |
| 48 | `P0.07` | `FLASH_CS` | `W25Q128` chip select (`R51` pull-up). **Was P0.20** |
| 49 | `AIN2/P0.04` | `BAT_ADC` | Battery divider (`R41`/`R42`/`C69`), SAADC AIN2 |
| 34 | `P1.15` | `GPS_RX_MCU` | `MAX-M10S` TXD → nRF (keep ≤ 19200 baud on this low-frequency pin) |
| 33 | `P1.13` | `GPS_TX_MCU` | nRF → `MAX-M10S` RXD |
| 40 | `P1.10` | `GPS_PPS` | `MAX-M10S` TIMEPULSE (FLARM / FANET slot timing) |
| 18 | `P1.00` | `SENS_SCK` | Barometer bus (`SPIM2`, `MS5611` alone) |
| 15 | `P0.21` | `SENS_MOSI` | Barometer bus. **Was P0.22** |
| 7 | `P0.14` | `SENS_MISO` | Barometer bus (through `R27`). **Was P0.24** |
| 24 | `P1.06` | `BARO_CS` | `MS5611` chip select (`R49` pull-up) |
| 13 | `P0.15` | `I2C_SDA` | `TWIM0`: `U9` IMU, `U10` mag |
| 14 | `P0.16` | `I2C_SCL` | `TWIM0`. **Was P0.17** |
| 22 | `P1.04` | `IMU_INT1` | `ISM330DHCX` INT1, wake-on-motion |
| 19 | `P1.01` | `BTN_UP` | `SW3`, internal pull-up, SENSE low wakes from System OFF |
| 20 | `P1.02` | `BTN_DN` | `SW5`, same |
| 21 | `P1.03` | `BTN_OK` | `SW4`, same |
| 23 | `P1.05` | `BTN_BACK` | `SW6`, same |
| 25 | `P1.07` | `LED_STAT` | `D6` through `R22`, high = on |
| 30 | `P1.12` | `GPS_PWR_EN` | `Q4` gate, low = GNSS on; `R25` pull-up keeps it off at reset |
| 31 | `P1.14` | `GPS_RST` | `MAX-M10S` reset; its internal pull-up holds it high at reset |
| 41 | `P0.02` | `CHG_CE` | `BQ24074` CE, low = charge; `R43` pull-down enables charging at reset |
| 42 | `P0.29` | `CHG_PGOOD` | low = USB present; `R44` pull-up |
| 43 | `P0.31` | `CHG_STAT` | low = charging; `R59` pull-up |
| 45 | `P0.28` | `AUDIO_BOOST` | `PAM8904` EN1; floats at reset, `R18` keeps the driver in standby |
| 46 | `P0.30` | `LCD_RST` | `J5` pin 10; `R60` pull-down holds the panel in reset |
| 6 | `P0.13` | `AUDIO_PWM` | `PAM8904` DIN tone (`PWM0`) |
| 16, 17 | — | `SWDIO`, `SWDCLK` | SWD debug (`J4`) |
| 11, 12 | — | `NRF_D-`, `NRF_D+` | Native USB-FS through `R17`/`R16` |
| 35, 38 | — | `+3V3` | `VDD` |
| 8 | — | `VBUS` | `VUSB` |
| 1, 9, 10, 28, 36, 37 | — | `GND` | Ground |
| 2, 29 | — | — | `ANT_LoRa`, `ANT_BT`: no-connect (see above) |
| the rest | P0.03, P0.05, P0.09, P0.10, P0.11, P0.18 (reset), P0.27, P1.08, P1.11 | — | **Spare** (no-connect flags). P0.05, P0.11, P0.27 and P1.08 are full-speed |

`SX1262` lines inside the module, not on any pad:

| GPIO | `SX1262` |
| :--- | :--- |
| P0.19 / P0.22 / P0.23 / P0.24 | SCK / MOSI / MISO / NSS |
| P0.25 / P0.17 / P0.20 | RESET / BUSY / DIO1 |
| — | DIO2 drives the TX/RX switch, DIO3 supplies the TCXO (1.8 V setting on the matching Heltec T114 board; confirm for the module) |

## Project Files & Verification Status

- Top-level schematic: [gemini-airio.kicad_sch](gemini-airio.kicad_sch) (`kicad-cli sch erc`: **0 errors, 0 warnings** in KiCad 10.0.6 after the module change)
- Sub-sheets: [power.kicad_sch](power.kicad_sch), [mcu_ui.kicad_sch](mcu_ui.kicad_sch), [sensors.kicad_sch](sensors.kicad_sch), [gnss.kicad_sch](gnss.kicad_sch) (`lora_rf.kicad_sch` was removed: the radio is inside the module)
- PCB layout: [gemini-airio.kicad_pcb](gemini-airio.kicad_pcb) — **91.0 mm × 54.0 mm** main board (solar wings removed), 4-layer stackup (`F.Cu` Signal + 50 Ω RF, `In1.Cu` GND, `In2.Cu` PWR, `B.Cu` Mixed), **176 footprints** (165 schematic parts incl. 6 DNP + 11 board-only mechanical/mounting/3D footprints). **`U15`, `C78`, `R54`–`R62` (`U15`, `C78` and `R54`–`R58` are no longer in the schematic) are parked off-board to the right (around x = 196–216 mm) and still need placing; every net whose pins changed in the outer-ring GPIO change was ripped up and needs re-routing**
  - `kicad-cli pcb drc --schematic-parity` (zones refilled): **0** schematic-parity issues, **0** clearance, **0** hole clearance, **85** `unconnected_items` (the ripped-up GPIO nets plus the parked parts), **0** `shorting_items` (the 3 old ones at the through-hole `RT1` and the stray via on `U1_CHG` went with the `RT1` change), **6** `starved_thermal`, **0** solder mask bridge, **0** `track_dangling`, **1** silk-over-copper warning (`D9` reference beside `RT1`)
- 3D Layout & Models: [gemini-airio.step](gemini-airio.step) + custom VRML models in [3dmodels/](3dmodels/) ([ST7305_29_Screen.wrl](3dmodels/ST7305_29_Screen.wrl), [LiPo_5060_Pouch.wrl](3dmodels/LiPo_5060_Pouch.wrl)) + renders in [renders/](renders/)
- BOMs: [bom.csv](bom.csv) (raw KiCad BOM with Manufacturer & MPN, in-BOM parts incl. `C9`/`C59`/`R32` DNP) and [bom_priced.csv](bom_priced.csv) (LCSC vs. DigiKey pricing comparison)

## Battery & thermistor (`J3`, `RT1`)

- `J3` is a 2-pin JST-PH (`S2B-PH-K-S`, right-angle, `B.Cu`): pin 1 = BAT+ (through `Q5`), pin 2 = GND. Same position and pin 1 as the old 3-pin part.
- `RT1` is always fitted: Murata `NCP18XH103F03RB` (10 kΩ 1 %, B25/50 = 3380 K, 0603) on `F.Cu` at (107.0, 77.0), inside the pouch outline. Footprint `airio_local:NTC_0603_ThermalIsland`:
  - pad 2 (GND side) sits on a 2.6 × 2.4 mm `F.Cu` island with 4 tented 0.3/0.6 mm thermal vias to a 4 × 4 mm masked `B.Cu` pad that the pouch rests on;
  - a rule area on every copper layer (zone fills not allowed) keeps the `GND`/`+3V3` planes and pours off the island and back pad, so the NTC follows the cell, not the board;
  - the island joins `GND` through one 0.15 mm (6 mil) neck track only, at (108.75, 77.9 → 80.6);
  - `U1_TS` runs from `U1` pin 1 on `F.Cu`, drops to `B.Cu` at (92.98, 71.88) and comes back up next to `RT1` at (106.175, 78.2).
- The `BQ24074` TS pin sources its own ~75 µA, so there is no bias resistor; with a B3380 part instead of the datasheet's 103AT-2 (B3435) the 0 °C / 50 °C trip points move by about 1 °C.
- `R3` (the DNP bench bypass) is gone: with `RT1` always fitted it would only shift the trip points.

## Firmware & Pre-Fabrication Checklist

- **Protected 1S LiPo & Software Power-Off:** Because onboard `DW01A` protection and `SW1` were removed, use a **2-wire 1S LiPo pouch with an integrated protection PCB (PCM)** on `J3` (pin 1 = BAT+, pin 2 = GND). The pack needs no NTC: `RT1` on the board does the charger's temperature sensing (0–50 °C charge window). Put the pouch flat over `RT1`'s back copper pad (a thin thermal pad or kapton helps). `Q5` blocks a reversed pack. Ship mode = unplug the battery. With `U4.EN` tied to `VSYS`, power-off uses `nRF52840` **System OFF** (wake via `SW3–SW6` buttons; `D7` keeps `MAX-M10S` `V_BCKP` alive for hot-start at ~`28 µA`, total System OFF sleep ~`95 µA` estimated from datasheet typicals: `TPS63031` ~29 µA, `MAX-M10S` backup 28 µA, `BQ24074` 4.3 µA, `R41`/`R42` 1.9 µA, ~12 µA from +3V3 into `U1` `EN1`'s internal 285 kΩ pull-down, sensors + `ST7305` + flash a few µA, plus buck-boost loss; the estimate predates the module, whose datasheet gives 9 µA deep sleep; and the pack's own protection PCB adds ~3 µA).
- **Charger control (P0.02 / P0.29):** drive `CHG_CE` high to stop charging, pulse it high then low to clear a 2 Hz safety-timer fault (`TMR` is open: 30 min pre-charge / 5 h fast-charge timers, which run at half speed while the input is current-limited, so a long current-limited charge can trip them; firmware should watch for the fault and restart charging); read `CHG_PGOOD` (low = USB present). `CHG_STAT` only shows the first charge cycle after power-up, so use `CHG_PGOOD` for input detection.
- **PCB routing to finish (power changes):** the PCB is synced to the schematic (`J10` removed; `J3` now 2-pin; `Q5`, `D10`, `R43`, `R44`, `C71`, `RT1` placed, unrouted; `C71` must sit at `U4` `VOUT`/`PGND`). `J3` pin 1 (`BAT_PACK`) must route through `Q5` (drain) and back to `+BATT` (source) at the now-dangling `+BATT` via at (101.25, 89.5); `D10` sits next to `J1`; `RT1` is an 0603 on `F.Cu` above the pouch (see below). **Single-sided assembly:** every SMD part is on the top side; the back carries only hand-soldered through-hole parts (`J3`, `SW2`); `SW3–SW6` and the right-angle SWD header `J4` are through-hole too but sit on the front. `U14` + `C73`/`R51`–`R53` and `J4` were moved to the top (unrouted). `BZ1` did not fit and is parked off-board at (205, 64) until it gets a top-side spot.
- **Power trace width (H):** `VBUS` (incl. the old `VIN_CHG` path), `+BATT` and the `VSYS` traces are routed at 0.14 mm, good for roughly 0.4–0.5 A on 1 oz copper. The charger is fixed in USB500 mode (≤ 475 mA input), so this is at its limit but workable; widen to ≥ 0.3 mm where there is room, for margin.
- **USB-Only Charge LED & `CHG_STAT` (P0.31):** `D4` (`CHG_AMBER`) is powered from `VBUS` so it lights only on USB ; `D9` (`BAT54ZFILM`) blocks `5 V` from reaching the nRF, and `R59` (100 kΩ to `+3V3`) pulls `CHG_STAT` up so charging reads low.
- **Display Flex (`J5` / H5):** 24-pin FPC pinout is verified against [datasheets/Osptek_YDP290H001-V3.pdf](datasheets/Osptek_YDP290H001-V3.pdf) (`YDP290H001-V3`, `Pin 18 = VGH`, `Pin 19 = NC`, `Pin 20 = VIV`, `Pin 21 = AVDD`, `Pin 22 = VNV`, `Pin 23 = NC`, `Pin 24 = VGL`), with `C54–C58` (`1 µF/25 V`) decoupling pins 18, 21, 20, 22, and 24 to `GND`; finish routing the remaining ratsnest connections in KiCad PCB Editor before ordering PCBs.
- **Power-Gated I/O Back-Powering (M5):** In firmware, set `GPS_TX_MCU` (P1.13) and `GPS_PPS` (P1.10) to input-disconnected and drive `GPS_RST` (P1.14) **low** *before* turning `Q4` off (`GPS_PWR_EN`, P1.12), so no pin back-powers the module through its ESD diodes.
- **Buses:** `SPIM3` = `ST7305` LCD + `W25Q128` flash (≤ 32 MHz); `SPIM1` = the module's internal `SX1262` (≤ 16 MHz), so LCD and flash traffic no longer delays the radio; `SPIM2` = `MS5611` alone; `TWIM0` (400 kHz) = `ISM330DHCX` (`0x6A`) + `LIS3MDL` (`0x1C`). Read the IMU from its FIFO.
- **NFC Pins (UICR):** `P0.09` and `P0.10` are the NFC pins and are unused (spare), so UICR `NFCPINS` can stay at its default.
- **Reset and clocks:** the module has a 32.768 kHz crystal, so use the LFXO instead of the internal RC oscillator. P0.18 (pad 5, reset, 10 kΩ pull-up in the module) is left unconnected; `SW2` still power-cycles `+3V3` through `U4` `EN`.
- **Control lines and sleep:** set the output levels before switching the pins to outputs. LCD: release `LCD_RST`, then send `SWRESET` (01h) before the init sequence. Before `System OFF`, enable the internal pull-up and `SENSE` low on the four button pins (P1.01, P1.02, P1.03, P1.05); the GPIOs keep their levels in System OFF.
- **3.3 V Rail Headroom under Peak Load (M10):** The piezo driver (`U7`) draws ~8 mA from `+3V3` while beeping in 3x mode; bench-measure `+3V3` droop on `U4` (`TPS63031`) at low battery during simultaneous LoRa `+22 dBm` TX, GNSS acquisition, and flash page-program/erase (`SX1262` `VR_PA` needs `≥ 3.3 V` for full `+22 dBm`).
- **USB Input Mode (H2):** The `BQ24074` is hard-wired to USB500 mode (`EN2` = GND, `EN1` = +3V3), with a fixed ~4.5 V `VIN-DPM` threshold. On USB the input limit is 475 mA (450–500 mA), so charge current is ~475 mA with the device off and ~440 mA while it runs (≈ 35 mA system load): a 1000 mAh pack charges in about 2 h 45 min off or 3 h running (estimates). With the `D1` Schottky gone, a 5 V source minus cable drop now sits above the `VIN-DPM` band on most cables, so USB charging is no longer throttled by a diode drop. Charging faster than ~475 mA would need ILIM mode back plus a lower `R4` and ≥ 0.5 mm charge-path traces.
- **RF VNA Tuning:** VNA-tune `C59`/`L9`/`C60` (`Pulse W3011` `AE2`) on the assembled PCB, and verify full all-layer ground keepout under `AE2` (`4.0 × 4.25 mm`). BLE and LoRa matching is inside the module.
