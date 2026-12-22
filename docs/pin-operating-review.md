# nRF52840 pin-by-pin operating review

Every `U6` GPIO was checked against the chip it drives, in each state the board can be in:

- **Reset / boot / DFU:** all nRF GPIOs are high-impedance inputs until firmware configures them.
- **Run.**
- **System ON sleep.**
- **System OFF:** pin configuration is retained.
- **GNSS power-gated:** `Q4` off.
- **Radio asleep, RF switch unpowered.**
- **USB, solar or battery only, down to the `TPS63031` cut-off.**
- **Debugger attached.**

Every logic rail is `+3V3` (`VDD = VDDH`), so there are no level-shifting cases. The one exception is the gated `VCC_GPS`.

Sources: nRF52840 PS v1.11, MAX-M10S DS R08, SX1261/2 DS rev 2.1, ISM330DHCX DS rev 7, LIS3MDL, MS5611-01BA03, PAM8904, BGS12WN6, ST7305 v0.2, W25Q128JV, all in `datasheets/`.

## Fixed in the schematic

| Problem | Datasheet basis | Fix |
| --- | --- | --- |
| `LORA_NSS` floats while the nRF is in reset. A low NSS selects the SX1262 on the shared SPI1 bus, and a falling NSS wakes it from sleep. | SX1262 Table 8-3: NSS is `IN`, no pull. | `R56` 100 kΩ pull-up |
| `IMU_CS` floats while the nRF is in reset. The ISM330DHCX drops its internal CS pull-up once `I2C_disable` and `DEVICE_CONF` are set, so after init nothing holds it deselected. | ISM330DHCX Table 18, CS | `R55` 100 kΩ pull-up |
| `LCD_CS` floats while the nRF is in reset. The LCD now shares SPIM3 with the flash, so flash traffic could be taken as LCD commands. | ST7305: CSB has no internal pull | `R54` 100 kΩ pull-up |
| `Q4` switched `VCC_GPS` (4.8 µF) on in microseconds. MAX-M10S `V_IO` (= `VCC_GPS`) must ramp no faster than 25 µs/V, and the inrush pulled down `+3V3`. | MAX-M10S §4.1, V_IO ramp 25–35000 µs/V | `R57` 10 kΩ gate series + `C78` 47 nF gate-drain: ~1.3 ms ramp (~390 µs/V), ~13 mA inrush. Gate low is still 0.3 V (Vgs ≈ −3 V, fully on). |

Flash (`R51`), baro (`R49`) and mag (`R23`) chip selects already had pull-ups. The ST7305 `RSTB` has an internal pull-up. The SX1262 `NRESET` has an internal 50 kΩ pull-up.

## Firmware rules these pins depend on

| Pin(s) | Rule | Why |
| --- | --- | --- |
| `GPS_TX_MCU` P1.15, `GPS_RST` P1.13, `GPS_RX_MCU` P0.03, `GPS_PPS` P1.14 | Before turning `Q4` off, set all four to input-disconnected with **no pull-ups**. Never drive or pull them high while `VCC_GPS` is off. | MAX-M10S: pins ≤ V_IO + 0.3 V; "in hardware backup mode PIOs must not be driven". An nRF pull-up on RX back-powers the module through TXD. |
| `GPS_RST` P1.13 | Drive it low only (S0D1 open-drain), for at least 1 ms. The module has a 10 kΩ internal pull-up. | Driving it high back-powers the module when it is off. |
| `GPS_RX_MCU` / `GPS_TX_MCU` | ≤ 19200 baud. | nRF low-frequency pins (≤ 10 kHz). |
| `IMU_INT1` P1.07 | No nRF pull-up on this pin. | ISM330DHCX: "pull-up must be avoided" on INT1 at power-on. It has an internal pull-down. |
| `SPI1_MISO` P0.04, `SPI3_MISO` P0.19 | Enable the nRF pull-down. | Every device tri-states MISO when deselected, which leaves the input floating. |
| SPI1 | SPI mode 0 only. At ISM330 init, write `I2C_disable = 1` and `DEVICE_CONF = 1`. Do not hold the bus lock while polling SX1262 `BUSY`. | The LIS3MDL has no I²C-disable bit; in mode 0, MOSI only changes while SCK is low, so no I²C START can form. |
| `RF_SW_PWR` P0.28 | Drive it high before any SX1262 TX. Always set a TX timeout. | BGS12WN6 VCtrl ≤ VDD. DIO2 goes high in TX; if the nRF resets mid-TX, the switch loses power while the radio keeps transmitting until its timeout. |
| `BAT_ADC` P0.02 | SAADC `TACQ = 40 µs`, gain 1/6, internal 0.6 V reference. | 500 kΩ source impedance; 4.2 V battery reads as 2.1 V. |
| `CHG_STAT` P0.14 | Internal pull-up, enabled while reading. | Open-drain `~CHG` through `D9`. The pull-up draws 0.25 mA only while charging. |
| `BTN_*` | Internal pull-up + `SENSE = low` for System OFF wake. | Buttons switch to GND with no external pull-ups. |
| `AUDIO_BOOST` P0.16 | Drive it as an output once booted. | It floats in reset, but `R18` holds `DIN` low, so the PAM8904 stays in shutdown. |
| System OFF | `RF_SW_PWR` low, `AUDIO_PWM` low, `LED_STAT` low, `GPS_PWR_EN` high or Hi-Z (`R25` holds it off), chip selects Hi-Z (pull-ups hold them), flash in Deep Power-Down. | Retained pin configuration sets the sleep current. |

## Checked and fine

- `BARO_CS`, `FLASH_CS`, `MAG_CS`: pulled up.
- `LORA_BUSY`, `LORA_DIO1`, `LORA_RST`: SX1262 outputs, and an input with an internal pull-up.
- `LCD_RST`: internal pull-up.
- `LCD_DC`, `LCD_TE`: nothing to check beyond the levels.
- `CHG_CE`: `R43` pull-down keeps charging enabled during reset.
- `CHG_PGOOD`: `R44` pull-up on an open-drain output.
- `LED_STAT`: about 0.5 mA, well inside standard drive.
- `SWO`, `MCU_RST`: fine; set UICR `PSELRESET`.
- `XL1`, `XL2`: 12 pF caps for a 9 pF crystal with about 2 pF stray.
- `AUDIO_PWM`: PAM8904 VIH = 0.5 × VIN.
- All SPI clocks are within every device's limit: SPIM3 ≤ 32 MHz against the ST7305 at ≥ 30 ns; SPIM1 ≤ 8 MHz against the slowest device at 10 MHz.

## Barometer on its own bus

MS5611 datasheet: "The best noise performance from the module is obtained when the SPI bus is idle and without communication to other devices during the ADC conversion." A vario converts almost continuously (2 × 8.2 ms per reading at OSR 4096). The MS5611 now has `SPIM2` to itself (`SPI2_SCK` P0.23, `SPI2_MOSI` P0.25, `SPI2_MISO` P0.24 via `R27`; `BARO_CS` stays on P1.11), so radio, IMU and mag traffic can never land during a conversion, and radio commands never wait for the baro.
