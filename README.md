<p align="center">
  <img src="custom_components/finderblissha/brand/logo.png" alt="Finder Bliss thermostat" width="200">
</p>

<p align="center">
  <a href="https://github.com/condatek/finderblissha/actions/workflows/validate.yml"><img src="https://github.com/condatek/finderblissha/actions/workflows/validate.yml/badge.svg?branch=main" alt="Tests and validation"></a>
  <a href="https://github.com/condatek/finderblissha/blob/main/LICENSE"><img src="https://img.shields.io/github/license/condatek/finderblissha" alt="License"></a>
  <a href="https://github.com/condatek/finderblissha/releases"><img src="https://img.shields.io/github/v/release/condatek/finderblissha" alt="Latest stable release"></a>
</p>

## Disclaimer
  
This project is not affiliated, associated, authorized, endorsed by, or in any way officially connected with Finder S.p.A.  
The Finder BLISS name, as well as related names, marks, emblems and images, are registered trademarks of their respective owners.  
This integration is provided for **research and interoperability purposes only**.  
Use it at your own risk.  
  
# Finder Bliss Thermostats (Home Assistant Custom Component)
  
A Home Assistant custom integration for **Finder BLISS** thermostats using the unofficial `pyFinderBliss` API client.  
  
### Supported devices  
  
| Model | Tag | Tested |  
|---|---|---|  
| Bliss WiFi Next (1C.91) | BLISS1 | Yes |  
| Bliss 2 | BLISS2 | Partial |  
  
---  
  
## Features  
  
### Climate entity  
  
- **Current & target temperature** monitoring and control  
- **HVAC modes**: Off (frost protection), Heat, Cool, Auto  
- **Heating / Cooling** — switching between Heat and Cool automatically changes the device season (Winter/Summer)  
- **HVAC action** — shows Heating, Cooling, or Idle based on the relay status  
- **Schedule presets** — select named schedule programs configured in the Finder Bliss app (e.g. "Estate", "Freddo PT")  
  
### Set schedule (service)  

`finderblissha.set_schedule` writes the thermostat's active weekly schedule and switches it to schedule mode (AUTO). Use it when there is no named preset to select, for example on a BLISS2, where the app cannot create presets.  

- `blocks`: one list of time blocks used on all seven days, or  
- `days`: one list per day, keyed `mon`..`sun` (or `1`..`7`); all seven are required.  

Each block has `from`, `to` (`HH:MM`) and `temp` (°C). A day starts at `00:00`, each block starts where the previous one ends, and the last ends at `24:00`. Temperatures are rounded to 0.5 °C and kept between 5 and 20 °C. Nothing is sent when the thermostat already runs that schedule in AUTO. The call fails if the Finder cloud does not confirm the change.  

```yaml
action: finderblissha.set_schedule
target:
  entity_id: climate.living_room_thermostat
data:
  blocks:
    - { from: "00:00", to: "06:30", temp: 17 }
    - { from: "06:30", to: "22:00", temp: 19.5 }
    - { from: "22:00", to: "24:00", temp: 17 }
```

Quote the times. Unquoted YAML reads `22:00` as the number 1320, which the service takes as minutes since midnight, so it still works; but a bare number always means minutes, so `to: 7` is 00:07, not 07:00. At most 12 blocks per day.  

### Sensors  
  
| Sensor | Device class | Unit | Category |  
|---|---|---|---|  
| Temperature | `temperature` | °C | — |  
| Humidity | `humidity` | % | — |  
| Battery | `battery` | % | Diagnostic |  
| Battery voltage | `voltage` | V | Diagnostic |  
| WiFi level | `signal_strength` | dBm | Diagnostic |  
| Mode | — | — | Diagnostic |  
| Set point | `temperature` | °C | — |  
| Manual set point | `temperature` | °C | — |  
| Season | — | — | Diagnostic |  
| Thermal differential | `temperature` | °C | Diagnostic |  
| Schedule | — | — | — |  
| Last sync | `timestamp` | — | Diagnostic |
  
The **Schedule** sensor shows the active preset name as its state and exposes per-day time blocks as attributes (e.g. `Monday: ["06:00-20:00: 19.0°C", "20:00-24:00: 18.0°C"]`).  
  
Battery percentage depends on the model. On BLISS1 (4xAA, 2S2P) it is linear from 2.1 V to 3.0 V, calibrated against the app's dots. On Bliss 2 (3xAAA in series) it follows an alkaline discharge curve from 3.3 V (empty) to 4.5 V (full), so one dot in the app should read below 30% (a starting calibration, to be refined against **Battery voltage**). A Bliss 2 reading outside 2.4–5.4 V shows the percentage as unknown. **Battery voltage** shows the raw reading.  
  
### Sync profile (select entity)  
  
On **BLISS1 devices only**, an editable select entity controls how often the thermostat synchronizes with the Finder cloud:  
  
| Profile | Interval |  
|---|---|  
| Energy saving | 30 min |  
| Normal | 15 min |  
| Fast | 5 min |  
| Super fast | 1 min |  
  
Categorized as a **Config** entity.  
  
### Credential management  
  
- **Reconfigure** — update username/password from the integration's settings page (three-dot menu)  
- **Reauth** — if credentials become invalid, Home Assistant automatically prompts for new ones  
  
---  
  
## Installation

### Home Assistant 2026.11 or later

[![Open Finder Bliss in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=condatek&repository=finderblissha&category=integration)

You can also open **Settings > Marketplace**, select **Add from link**, and enter `condatek/finderblissha`. Connect GitHub if prompted and choose **Integration** if asked for the type. Open the repository entry and select **Install**.

Home Assistant automatically migrates existing HACS installations to Marketplace when you upgrade. [Home Assistant migration guide](https://www.home-assistant.io/integrations/marketplace/#coming-from-hacs)

### Earlier Home Assistant versions

In HACS, open **Custom repositories** from the three-dot menu. Add `https://github.com/condatek/finderblissha` as an **Integration**, download it, and restart Home Assistant.

## Configuration

After installation and any requested restart:
  
1. Go to **Settings > Devices & Services > Integrations**.  
2. Click **ADD INTEGRATION**.  
3. Search for **"Finder Bliss Thermostats"**.  
4. Enter your Finder Bliss app credentials (email and password).  
5. The integration validates the credentials and creates climate, sensor, and select entities for each thermostat.  
  
To update credentials later, go to the integration entry, click the three-dot menu, and select **Reconfigure**.  
  
## Manual Installation (Not Recommended)  
  
1. Download the contents of this repository.  
2. Copy the entire `finderblissha` folder into your Home Assistant's `custom_components` directory (e.g. `/config/custom_components/finderblissha/`).  
3. Restart Home Assistant.  
4. Follow the configuration steps above.  
  
---  
  
## Notes  
  
- The integration communicates via the Finder Bliss cloud API (OAuth2 + SignalR WebSocket). It does **not** use local/Bluetooth communication.  
- **BLISS1 manual duration:** use the **Manual override duration** control on each BLISS1 device page, in hours (1–168), or 0 for indefinite manual mode. It applies to subsequent temperature or manual-mode commands; changing the control does not change an active override. The control shows the saved preference, while the **Active manual override** sensor reports the active cloud override. Existing account settings become the initial per-device default. Finite durations beyond one hour need physical-device validation.
- **Off mode** on BLISS1 devices activates frost protection (anti-freeze), not a full power-off.  
- Thermal differential (hysteresis) is exposed as a read-only diagnostic sensor. It can be configured from the Finder Bliss app.  
- **Integration diagnostics:** download them from the integration's menu to inspect coordinator health and redacted device schedule formats. Credentials, device identifiers, names and raw schedule values are not included.
- The API is unofficial and may break if Finder changes their cloud service.  
- **State capture (off by default):** to see exactly what changes when you edit something in the Finder app, set the logger `custom_components.finderblissha.capture` to `debug` (Developer tools → Actions → `logger.set_level`). The first sync logs each device's settings as `path = value`, and later syncs and every write log only what changed. Device identifiers, names and account data are redacted. Set it back to `warning` when done. Debug logging for the integration as a whole does not turn it on.  

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history.

---

## Credits and Thanks

This significant update to the Finder Bliss Home Assistant integration was made possible by the dedicated work and contributions from the community.

*   **@marl1w** for the extensive development and feature enhancements in this Pull Request, greatly expanding BLISS1 support, improving reliability, and bringing the integration closer to Home Assistant's best practices. Your efforts are highly appreciated!
*   **@MarcoBischero** for identifying the root cause of the authentication failures in issue #4.
*   **@wolverrinester** and **@aktasway-it** for their valuable testing and confirmation of the fix for issue #4.

Your contributions are essential to the continuous improvement of this project!

---

## Contributing  
  
Contributions to this project are welcome! If you'd like to help develop features or improve functionality, please fork the repository and create a pull request.  
