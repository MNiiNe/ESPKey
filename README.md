# ESPKey

6-button macro pad (ESP8266 NodeMCU) that controls Chrome/YouTube volume and media keys. Windows.

| Button | Pin | Action |
|---|---|---|
| 1 | D1 | Volume up (Chrome only) |
| 2 | D2 | Volume down (Chrome only) |
| 3 | D5 | Mute Chrome |
| 4 | D6 | Next track |
| 5 | D7 | Play / Pause |
| 6 | D3 | Previous track |

Buttons connect between pin and GND. Don't hold button 6 while plugging in.

## Use (no Python, no cmd)
1. Flash `firmware/espkey.ino` once (Arduino IDE, NodeMCU 1.0, 115200).
2. Download **ESPKey.exe** from the Releases page and double-click it.
3. A tray icon appears (green = board connected). It starts with Windows automatically.

Tray menu: **Pause** releases the COM port (for Arduino IDE), **Start with Windows** toggle, **Quit**.

On a new PC: just copy ESPKey.exe and run it (CH340/CP2102 driver may be needed).

## Getting ESPKey.exe
GitHub builds it automatically: **Actions -> Build ESPKey.exe -> latest run -> Artifacts**, or create a release tag like `v1.0` to publish it on the Releases page.

---
# ESPKey (عربي)
شغّل ESPKey.exe بدبل كليك. يظهر في شريط المهام (أخضر = اللوحة متصلة) ويشتغل مع الويندوز. لرفع كود على اللوحة اضغط على الأيقونة ← Pause.
