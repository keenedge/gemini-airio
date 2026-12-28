# Gemini AirIO: making the BOM fully sourceable on LCSC

Checked live on lcsc.com on 24 Dec 2026. Every stock count and price below is from the LCSC listing, and every fit claim was checked against the LCSC-hosted datasheet and the current PCB footprint. No design files were changed.

Bought separately, as you said: the Heltec HT-N5262M-HF (U6), the LCD and the LiPo. Everything else is covered below. Apart from U6, nothing else in the BOM is missing from LCSC.

## Substitutions

| Ref | Current part | Problem at LCSC | Substitute (LCSC #) | Stock | Price | Fit |
|---|---|---|---|---|---|---|
| D7, D9 | ST BAT54ZFILM, SOD-123 | Not listed | onsemi **BAT54T1G** (C152458) | 110,100 | $0.0256 @20+ | **Drop-in.** SOD-123, pin 1 = cathode, pin 2 = anode (onsemi datasheet). Matches the current pads (D7 pad 1 = V_BCKP, D9 pad 1 = U1_CHG). Same 30 V / 200 mA Schottky. Change the MPN only. |
| C60 | Murata GRM1555C1H1R8BA01D, 1.8 pF 0402 | Not available, NRND | Murata **GJM1555C1H1R8BB01D** (C76902) | 2,460 | $0.0289 @20+ | **Drop-in.** 1.8 pF ±0.1 pF, 50 V, C0G, 0402, the same tolerance class as the current part (high-Q RF series, good for the antenna match). Cheaper alternative: Yageo CC0402BRNPO9BN1R8 (C327209), 391,600 in stock, $0.0034 @100+. |
| C71 | Murata GRM21BR61A226ME51L, 22 µF 0805 10 V | 0 stock | Samsung **CL21A226MAQNNNE** (C45783) | 332,020 | $0.0447 @20+ | **Drop-in.** 22 µF ±20%, 25 V, X5R, 0805. Higher voltage rating, and it is a JLC **Basic** part. |
| C75 | Murata GRM21BR71E225KA73L, 2.2 µF 0805 25 V | Discontinued | Samsung **CL21B225KAFNNNE** (C19110) | 410,340 | $0.0189 @10+ | **Drop-in.** Same spec: 2.2 µF ±10%, 25 V, X7R, 0805 (PAM8904 charge-pump cap). |
| J1 | GCT USB4105-GF-A | 0 stock | GCT **USB4105-GF-A-060** (C3025063) | 120 | $1.4705 @1+ | **Drop-in.** Same GCT datasheet and same recommended PCB layout. The only difference is shell-stake length: 0.60 mm instead of 0.95 mm. On a 1.6 mm board the stakes still sit in the plated slots, but they don't poke through, so hand-solder them from the top. Stock is shallow (120). |
| J4 | 2x5 1.27 mm straight (vertical) THT SWD header | - | hanxia **HX PZ1.27-2x5P ZZ** (C22438120) | ~1,433 | $0.0598 @10+ | **Changed 2026-12-28 from right angle (WZ, C22438111) to straight.** Same 1.27 x 1.27 pad grid, footprint now PinHeader_2x05_P1.27mm_Vertical. Re-check stock and datasheet hole size before ordering. DigiKey alternative: Samtec FTSH-105-01-L-DV. |
| SW2 | C&K PTS645VL39-2 LFS, 130 gf | 0 stock | C&K **PTS645VK39-2 LFS** (C285519) | 5,343 | $0.3717 @1+ | **Drop-in.** Same PTS645 datasheet and same right-angle 3.85 mm body and footprint. Only the actuation force letter changes: K = 260 gf instead of L = 130 gf, so the button feels stiffer. |
| SW3–SW6 | APEM MJTP1250, 6x3.5 mm, 5 mm, 2-pin THT | 0 stock (4 per board) | XKB **TC-1101T-B-B-B** (C500070), 160 gf | 930 | $0.0482 @10+ | **Drop-in.** XKB drawing: 6.0 x 3.5 mm body, 2 pins at 6.50 mm, Ø1.25 mm holes (the footprint has 6.5 mm pitch and a 1.3 mm drill), H = 5.0 mm. The 160 gf force is close to the MJTP1250's 180 gf. A stiffer 260 gf version is TC-1101T-C-B-B (C500068), 4,310 in stock. |
| U10 | ST LIS3MDLTR magnetometer | 0 stock; no other LCSC listing | ST **LIS2MDLTR** (C919695) | 1,733 | $5.5476 @1+ | **Same footprint, but the schematic changes.** Both parts are LGA-12 2x2 mm at 0.5 mm pitch, so the land pattern stays (the LIS2MDL is 0.7 mm tall instead of 1.0 mm). The pin functions differ, though, so U10 needs a new symbol and new wiring (see the table below). C1 goes from 100 nF to 220 nF. The I2C address is fixed at 0x1E with no SA1 pin, so R30 goes. Different register map: the firmware driver must change. There is no in-stock pin-compatible LIS3MDL replacement on LCSC. |
| C27 (only if U10 is swapped) | 100 nF (U10 C1) | — | Yageo **CC0603KRX7R7BB224** (C106249), 220 nF 16 V X7R 0603 | 22,250 | $0.0103 @50+ | Value change that the LIS2MDL datasheet requires (C1 = 220 nF, low ESR, placed close to pins 5 and 6). Same 0603 footprint. |
| U14 | Winbond W25Q128JVSIQ | 0 stock (both listings) | GigaDevice **GD25Q128ESIGR** (C2928891) | 15,255 | $1.2117 @1+ | **Drop-in hardware.** 128 Mbit SPI NOR, SOP-8 208 mil, standard pinout (1 CS#, 2 SO, 3 WP#, 4 VSS, 5 SI, 6 SCLK, 7 HOLD#/RESET#, 8 VCC), matching the current U14 wiring. Firmware: the JEDEC ID differs (GigaDevice), so a driver that whitelists IDs needs the entry added. If you'd rather stay on Winbond: W25Q128JVSIM (C2613930), the same die family, 75 in stock, $3.19. |

### LIS3MDL to LIS2MDL pin mapping (U10)

| Pin | Now (LIS3MDL) | Current net | LIS2MDL function | Net it must have |
|---|---|---|---|---|
| 1 | SCL | I2C_SCL | SCL | I2C_SCL (unchanged) |
| 2 | Reserved → GND | GND | NC | GND is OK (unchanged) |
| 3 | GND | GND | CS (1 = I2C) | **+3V3** |
| 4 | C1 | C27 (100 nF) | SDA | **I2C_SDA** |
| 5 | Vdd | +3V3 | C1 | **C27, 220 nF to GND** |
| 6 | Vdd_IO | +3V3 | GND | **GND** |
| 7 | INT | NC | INT/DRDY | NC, or route to a spare GPIO |
| 8 | DRDY | NC | GND | **GND** |
| 9 | SDO/SA1 | R30 (10k) | Vdd | **+3V3** (delete R30) |
| 10 | CS | +3V3 | Vdd_IO | +3V3 (unchanged) |
| 11 | SDA | I2C_SDA | NC | Any; easiest to leave it unconnected |
| 12 | Reserved → GND | GND | NC | GND is OK (unchanged) |

Put a 100 nF decoupling cap close to pin 9. The existing U10 decoupling cap can be reused if it sits next to the pin.

## Parts that stay but have low LCSC stock (fine for 5 boards)

- AE2 Pulse W3011 (C6604735): 299
- J5 Amphenol F32Q-1A7H1-11024 (C3168917): 906
- J1 substitute USB4105-GF-A-060: 120

## Steps to apply

1. **MPN-only swaps (no layout change):** in the schematic, set the MPN/Manufacturer fields for D7, D9, C60, C71, C75, J1, J4, SW2, SW3–SW6 and U14 to the substitutes above. Adding an `LCSC` field with the C-number to each symbol is worth doing too, so JLC's BOM matcher picks the exact part.
2. **U10:** replace the LIS3MDL symbol with an LIS2MDL symbol, keeping footprint `Package_LGA:LGA-12_2x2mm_P0.5mm`. Rewire per the pin table, change C27 to 220 nF (C106249) and delete R30. Update from schematic to PCB, then reroute U10's pads; it's a small local reroute because the footprint doesn't move.
3. **Firmware:** switch the magnetometer driver to LIS2MDL (WHO_AM_I register 0x4F returns 0x40, I2C address 0x1E). If the flash driver checks JEDEC IDs, add the GD25Q128E ID.
4. Re-export the BOM and run DRC.

After these swaps, every placed part except U6 (Heltec) has an in-stock LCSC listing. Almost all are JLC **Extended** parts. Basic: AO3401A and the new CL21A226MAQNNNE.
