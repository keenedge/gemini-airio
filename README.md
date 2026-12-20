# Gemini AirIO v2.0 — Paraglider Vario Hardware Design (KiCad 10)

An open-hardware paraglider variometer and flight instrument designed in **KiCad 10.0.7**, built around a **bare Nordic `nRF52840` (`aQFN-73`)**, a centered **2.9" `ST7305` reflective SPI LCD (`B50B`) via 24-pin 0.5 mm FPC**, dual top-layer solar panels, 4-layer RF + signal/GND/power/mixed PCB stackup, barometric + 9-DOF IMU fusion, USB-C + solar 1S LiPo power, multi-constellation GNSS (`U.FL`), and an 868/915 MHz FLARM/FANET LoRa transceiver (`U.FL`).

## Physical Stackup & Mechanical Layout (`135.0 × 54.0 mm` Compact Landscape Panel / `91.0 × 54.0 mm` Main Board)

- **Detachable Solar Wings (Short Sides, `0..22 mm` & `113..135 mm`)**:
  - Two `18.0 × 50.0 mm` monocrystalline solar panels on the top layer with **zero components and zero copper planes underneath**.
  - Separated from the main board at `x = 22.0 mm` and `x = 113.0 mm` by **3× `1.6 mm` routed breakaway slots** and **2× mouse-bite perforation tabs per side** (`5× 0.5 mm` NPTH holes at `0.8 mm` pitch) so the wings can be cleanly snapped off.
- **1.0 cm Buffers (`22..32 mm` & `103..113 mm`)**:
  - Dedicated `10.0 mm` structural buffer between each mouse-bite line and the centered screen edge, housing all **4× M2.5 mounting holes (`H1–H4`)** centered at `x = 27.0 / 108.0 mm`, `y = 6.0 / 48.0 mm` (`81.0 × 42.0 mm` hole pattern).
- **Top Exposed Edge (`F.Cu` — Antennas Only, `y = 0..11.4 mm`)**:
  - `2450AT18A100` BLE chip antenna (`AE1`, all-layer copper keepout underneath) + harmonic match (`L8`, `C53`, `L7`, `C52`); Pulse `W3011` onboard 1575.42 MHz GPS ceramic chip antenna (`AE2`, all-layer keepout underneath) + 0402 Pi match (`C59`, `L9`, `C60`) & 0 Ω path selector (`R31` populated default for `AE2`, `R32` DNP for optional `U.FL` `J7`); and FLARM/LoRa `U.FL` (`J8`).
- **Bottom Exposed Edge (`F.Cu` — Controls & USB-C, `y = 42.6..54.0 mm`)**:
  - 4 glove-friendly tactile buttons (`SW3–SW6`) flanking centered USB-C (`J1`), ESD diode (`D3`), and status LEDs (`D4–D6`) with adjacent passives (`R1/R2`, `R7/R8/R22`).
- **Centered Landscape Display & Under-Screen Zone (`32.025..102.975 × 11.45..42.55 mm`)**:
  - `B50B` 2.9" `ST7305` reflective LCD (`70.95 × 31.10 mm` landscape) driven via 24-pin 0.5 mm FPC (`J5`, Amphenol `F32Q`) at the screen's left edge.
  - **All electronics sit under the screen**: RF ICs (`MAX-M10S` `U11`, `SX1262` `U12`, `0900FM15K0039` `FL1`, `BGS12WN6E6327` `U13`, `32 MHz` TCXO `Y2`), bare `nRF52840` (`U6`), crystals (`Y1`, `Y3`), sensors (`U8–U10`), power/charger/protection/fuel gauge/regulators (`U1–U5`, `L1–L2`, `Q1–Q2`, `D1/D2/D8`, `R11`, `SW1`), audio (`U7`, `BZ1`), load switches (`Q3`, `Q4`, `D7`), microSD (`J6`), SWD (`J4`), bottom through-hole JST-PH connectors (`J2`, `J3`, `J9`), and the `44 × 28 mm` 1S LiPo pouch on `B.Cu`.
- **4-Layer Stackup (Main Board Only, `x = 23.4..111.6 mm`)**:
  - `F.Cu` (Signal + 50 Ω RF) → `In1.Cu` (`GND` plane, voided under `AE1` & `AE2`) → `In2.Cu` (`+3V3` main plane + `VSYS` and `+5V` islands) → `B.Cu` (Mixed `GND` pour + bottom routing).

## System Architecture

| Subsystem | Sheet | Key Components | Highlights |
| :--- | :--- | :--- | :--- |
| **MCU & 2.4 GHz BLE** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | Bare `nRF52840-QIAA` (`U6`, `aQFN-73`) + `2450AT18A100` (`AE1`) | Normal-voltage mode (`VDD`=`VDDH`=`+3V3`), internal `REG1` DC/DC (`15 nH` + `10 µH`), 32 MHz HFXO (`Y3`) + 32.768 kHz LFXO (`Y1`), 4-component harmonic-suppression RF match, native USB-FS, 10-pin SWD (`J4`) |
| **Display** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | `B50B` 2.9" `ST7305` Reflective LCD (`J5` 24-pin 0.5 mm FPC) | **3.3 V native** 4-wire SPI (`SPIM3`), zero backlight, sunlight-readable reflective TFT, `RST`, `DC`, `CS`, `TE`, plus `C54–C58` internal bias/boost caps |
| **Vario Audio** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | `PAM8302AAD` (`U7`) + `PKLCS1212E` (`BZ1`) | BTL Class-D (~10 Vpp differential on `+5V` rail); `AUDIO_EN` gates both `MCP1640B` (`U5`) and `U7` `~SD` for 0 µA idle boost draw |
| **Storage & UI** | [mcu_ui.kicad_sch](mcu_ui.kicad_sch) | Hirose `DM3AT-SF` (`J6`) + `SW3–SW6` + `D6` | Power-gated microSD (`Q3` `AO3401A`) for IGC logging; 4 bottom-edge tactile buttons |
| **Baro + 9-DOF IMU** | [sensors.kicad_sch](sensors.kicad_sch) | `MS5611-01BA` (`U8`), `ISM330DHCX` (`U9`), `LIS3MDL` (`U10`) | Baro & 6-axis IMU on dedicated `SPIM1` (`33 Ω` `R27` on `MS5611` SDO); 3.3 V-native logic; 3-axis mag on `I2C0` |
| **GNSS** | [gnss.kicad_sch](gnss.kicad_sch) | u-blox `MAX-M10S` (`U11`), Pulse `W3011` (`AE2`) + optional `U.FL` (`J7`) | Onboard GPS chip antenna (`AE2`) + Pi match (`C59`/`L9`/`C60`) default via `R31` (`R32` DNP switches to external `U.FL` `J7`), 1 PPS (`GPS_PPS`), power-gated `VCC` (`Q4`) + `BAT54` `V_BCKP` |
| **FLARM / FANET Radio** | [lora_rf.kicad_sch](lora_rf.kicad_sch) | `SX1262IMLTRT` (`U12`), 32 MHz TCXO (`Y2`), `0900FM15K0039` (`FL1`), `BGS12WN6E6327` (`U13`), `U.FL` (`J8`) | +22 dBm TX, DC-DC buck (`15 µH`), `DIO3`-powered 1.8 V TCXO (`10 Ω` RC), dual-band 868/915 MHz IPD balun/filter, `DIO2`-controlled SPDT RF switch |
| **Power, Solar & LiPo** | [power.kicad_sch](power.kicad_sch) | USB-C (`J1`), Solar JST-PH (`J2`, `J9`), LiPo JST-PH (`J3`), `BQ24074RGT` (`U1`), `AP9101CK6` (`U2`), `BQ27441DRZR-G1A` (`U3`), `TPS63031DSK` (`U4`), `MCP1640B` (`U5`) | Triple Schottky OR-ing (`D1`/`D2`/`D8`), `BQ24074` VIN-DPM solar tracking + DPPM power-path, 1S LiPo protection (`Q1`/`Q2`), I2C fuel gauge (`10 mΩ` shunt `R11`), 3.3 V buck-boost (`SW1` slide switch) + gated 5.0 V audio boost |

## Bare `nRF52840` (`aQFN-73`) Pin Mapping

| Ball | Pin Name | Net | Function |
| :--- | :--- | :--- | :--- |
| `J1`, `K2`, `L1`, `M2`, `N1`, `P2` | `P0.04`–`P0.08`, `P1.08` | `LCD_SCK`, `LCD_MOSI`, `LCD_CS`, `LCD_DC`, `LCD_RST`, `LCD_TE` | `B50B` 2.9" `ST7305` LCD (`SPIM3`, 3.3 V) |
| `R1`, `A20` | `P1.09`, `P1.10` | `AUDIO_EN`, `AUDIO_PWM` | Gates 5 V boost (`U5`) + audio amp (`U7`) & PWM |
| `B17`, `A16`, `B15`, `T2` | `P1.12`, `P1.13`, `P1.14`, `P0.11` | `BTN_UP`, `BTN_OK`, `BTN_DN`, `BTN_BACK` | Navigation buttons (active low) |
| `A14` | `P1.15` | `LED_STAT` | Status LED |
| `B13`, `A10`, `B9`, `A8`, `A12` | `P0.03`, `P0.29`–`P0.31`, `P0.02` | `GPS_PWR_EN`, `GPS_RX_MCU`, `GPS_TX_MCU`, `GPS_PPS`, `GPS_RST` | `MAX-M10S` GNSS UART & power gate |
| `G1`, `H2`, `B11`, `U1` | `P0.26`–`P0.28`, `P0.12` | `I2C_SDA`, `I2C_SCL`, `BAT_ALERT`, `CHG_STAT` | `I2C0` (`BQ27441`, `LIS3MDL`) & charger status |
| `AD8`, `AC9`, `AD10`, `AC11`, `AD12`, `AC15` | `P0.13`–`P0.17`, `P0.19` | `SD_SCK`, `SD_MOSI`, `SD_MISO`, `SD_CS`, `SD_DET`, `SD_PWR_EN` | microSD `SPIM2` & power gate |
| `AD16`, `AC17`, `AD18`, `AC19`, `AD20`, `AC21` | `P0.20`–`P0.25` | `SENS_SCK`, `SENS_MOSI`, `SENS_MISO`, `BARO_CS`, `IMU_CS`, `IMU_INT1` | `MS5611` + `ISM330DHCX` `SPIM1` |
| `AD22`, `W24`, `V23`, `U24`, `T23`, `R24`, `P23` | `P1.00`, `P1.02`–`P1.07` | `LORA_SCK`, `LORA_MOSI`, `LORA_MISO`, `LORA_NSS`, `LORA_BUSY`, `LORA_DIO1`, `LORA_RST` | `SX1262` `SPIM0` & radio control |
| `AD2`, `AD4`, `AD6`, `AC5` | `VBUS`, `D-`, `D+`, `DECUSB` | `VBUS`, `NRF_DM`, `NRF_DP`, `NRF_DECUSB` | Native USB-FS (`27 Ω` series resistors + 4.7 µF `DECUSB`) |
| `B24`, `A23`, `D2`, `F2` | `XC1`, `XC2`, `XL1`, `XL2` | `XC1`, `XC2`, `XL1`, `XL2` | 32 MHz HFXO (`Y3`) & 32.768 kHz LFXO (`Y1`) |
| `H23`, `F23` | `ANT`, `VSS_PA` | `NRF_ANT`, `GND` | 4-component 2.4 GHz RF match → `2450AT18A100` (`AE1`) |
| `AC24`, `AA24`, `AC13` | `SWDIO`, `SWDCLK`, `~{RESET}` | `SWDIO`, `SWDCLK`, `MCU_RST` | SWD debug & Reset button |

## Project Files & Verification Status

- Top-level schematic: [gemini-airio.kicad_sch](gemini-airio.kicad_sch) (`kicad-cli sch erc`: **0 Errors, 0 Warnings**)
- Sub-sheets: [power.kicad_sch](power.kicad_sch), [mcu_ui.kicad_sch](mcu_ui.kicad_sch), [sensors.kicad_sch](sensors.kicad_sch), [gnss.kicad_sch](gnss.kicad_sch), [lora_rf.kicad_sch](lora_rf.kicad_sch)
- PCB layout: [gemini-airio.kicad_pcb](gemini-airio.kicad_pcb) — **135.0 mm × 54.0 mm** compact landscape panel (**91.0 mm × 54.0 mm** main board + two `22.0 mm` mouse-bite detachable solar wings), 4-layer stackup (`F.Cu` Signal + 50 Ω RF, `In1.Cu` GND, `In2.Cu` PWR, `B.Cu` Mixed), **158 footprints** (147 schematic parts incl. 3 DNP + 4 M2.5 mounting holes + 4 mouse-bite tabs + 3 3D assembly anchors; all 81 non-RF passives placed beside their target pins, avg `3.73 mm`)
  - `kicad-cli pcb drc --refill-zones`: **0** clearance, **0** shorting items, **0** courtyard overlap, **0** hole clearance, **0** via dangling, **0** keepout/items-not-allowed, **0** copper/silk edge clearance, **0** malformed outline (`166` `unconnected_items`, `126` `silk_over_copper`, `115` `silk_overlap`, `1` `starved_thermal` remain for final interactive KiCad routing cleanup)
- 3D Layout & Models: [gemini-airio.step](gemini-airio.step) + custom VRML models in [3dmodels/](3dmodels/) ([ST7305_29_Screen.wrl](3dmodels/ST7305_29_Screen.wrl), [Solar_Panel_70x18.wrl](3dmodels/Solar_Panel_70x18.wrl), [LiPo_5060_Pouch.wrl](3dmodels/LiPo_5060_Pouch.wrl)) + renders in [renders/](renders/)
- BOMs: [bom.csv](bom.csv) (raw KiCad BOM, 147 parts incl. 3 DNP) and [bom_priced.csv](bom_priced.csv) (grouped BOM with LCSC part numbers, live stock and price breaks, checked 2026-12-20: ~$64/board at single-unit prices, ~$58/board for a 10-board build)
- Schematic review: [SCHEMATIC_REVIEW.md](SCHEMATIC_REVIEW.md) (7 must-fix connection errors found against datasheets, plus out-of-stock parts and substitutes)

> **Before ordering**: Confirm the 24-pin `ST7305` FPC flex pinout against your specific `B50B` glass module datasheet (`J5` maps pins 1–24 per standard EastRising/Raystar/GDTL029T51 ST7305 24-pin 0.5 mm FPC assignment with `VGL`/`VGH`/`VGHL`/`VDDA` 25 V charge-pump caps `C54–C58`), and finish routing the remaining signal ratsnest connections in KiCad PCB Editor.
