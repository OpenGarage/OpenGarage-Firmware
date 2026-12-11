# OpenGarage Firmware and Documentation

This GitHub repository contains the firmware source code and documentation for OpenGarage. For product details, visit [https://opengarage.io](https://opengarage.io).

For official firmware release notes, visit the [OpenGarage Firmware Releases](https://github.com/OpenGarage/OpenGarage-Firmware/releases) page on GitHub.

## Documentation

- [**FAQ**](faq.md)
- [**User Manual** (latest)](manual/index.html)
- [**API Reference** (latest)](api/index.html)
- **Guides**
    - [Remote Access with OTC](guides/remote-access-otc.md)
    - [Setting Up Email Notifications](guides/email-notifications.md)
    - [DIY Security+ 3.0 Adapter](guides/diy-security-adapter.md)
    - [Using OpenGarage with IFTTT](guides/using-opengarage-with-ifttt.md)

## Latest Firmware

**OpenGarage stock firmware 1.2.7.** See the [firmware update instructions](#firmware-update-instructions).

## Alternative Firmware

Both options below provide door control and vehicle sensing. With compatible Security+ hardware and openers, both also support the opener light, remote lock, and obstruction reporting.

**Home Assistant.** The [ESPHome firmware](https://github.com/OpenGarage/OpenGarage-ESPHome) provides native support for Home Assistant. It connects locally over an encrypted connection, without an MQTT broker or cloud account.

**Apple Home.** The [HomeKit firmware](https://github.com/OpenGarage/OpenGarage-HomeKit) provides native support for Apple Home, without a bridge or cloud account. An Apple TV or HomePod can serve as a home hub for remote access, automations, and notifications.

## OpenGarage's Built-in Web UI

![AP homepage](1.2.7/screenshots/gallery/1_wifi.png){width="220" style="vertical-align:top;margin-bottom:6px"} ![Homepage](1.2.7/screenshots/gallery/2_home.png){width="220" style="vertical-align:top;margin-bottom:6px"} ![Log](1.2.7/screenshots/gallery/3_log.png){width="220" style="vertical-align:top;margin-bottom:6px"}
![Basic Options](1.2.7/screenshots/gallery/4_options_basic.png){width="220" style="vertical-align:top;margin-bottom:6px"} ![Integration](1.2.7/screenshots/gallery/5_options_integration.png){width="220" style="vertical-align:top;margin-bottom:6px"} ![Advanced Options](1.2.7/screenshots/gallery/6_options_advanced.png){width="220" style="vertical-align:top;margin-bottom:6px"}

---

## Firmware Compilation Instructions

**<u>NOTE</u>:** Modern AI coding agents such as **Codex** or **Claude Code** can manage firmware build tools, compile and upload firmware, and make code changes on your behalf given high-level instructions. If you prefer to compile or modify the code manually, follow the VS Code workflow below.

### Environment Setup
1.  Download and unzip (or git clone) this (`OpenGarage-Firmware`) repository.
2.  Install the latest LTS version of Node.js from [https://nodejs.org/](https://nodejs.org/) if you don't already have it.
3.  In your terminal, navigate to the `OpenGarage-Firmware/OpenGarage` folder (the source code folder) and run `npm install html-minifier-terser`.
4.  Install Visual Studio Code (VS Code) from [https://code.visualstudio.com/](https://code.visualstudio.com/), if you don't already have it.
5.  Launch VS Code and install the **PlatformIO** extension.

### Building the Firmware
1.  In VS Code, click `File -> Open Folder` and select the `OpenGarage-Firmware/OpenGarage` folder.
2.  PlatformIO will recognize the `platformio.ini` file in that folder, which contains all the libraries and settings needed to compile the firmware.
3.  Click the **PlatformIO: Build** button (with the checkmark icon ✓) in the blue status bar at the bottom of the screen to build the firmware.

### Making Changes to the UI
* The built-in web UI files are located in the `html` subfolder.
* You do not need to run any scripts manually. When you build the project, a Python script (`run_prebuild.py`) automatically calls the `compress_htmls.mjs` script to minify, compress, and convert the HTML files into firmware program strings stored in `htmls.h`, which are then compiled into the final firmware.
* After editing any files in the `html` folder, simply build the project again.

---

## Firmware Update Instructions

OpenGarage supports OTA (over-the-air) firmware updates through its web interface. Firmware updates must be performed on your local network; they are not available remotely via OTC.

Open your OpenGarage's homepage and click **Firmware Update** at the bottom.

### One-Click Firmware Update

One-click update is available from **firmware 1.2.6**. Your browser needs Internet access to download the release. If you are running an older firmware, use [Manual Firmware Update](#manual-firmware-update) below for the first upgrade.

1. Enter your **Device Key** on the update page.
2. Under **One-Click Firmware Update**, select a firmware release. Click **Release Notes** to read about its changes.
3. Click **Install Update** and confirm. The browser downloads and checks the firmware, then uploads it to OpenGarage.
4. Wait for the success message and automatic restart, then use **Back to OpenGarage**.

### Manual Firmware Update

If one-click update is unavailable or does not work, update manually.

1. [Download a firmware file](#list-of-opengarage-firmwares) (e.g. `og_x.x.x.bin`, where `x.x.x` is the firmware version).
2. On the Firmware Update page, enter your **Device Key** and select the downloaded `.bin` file.
    * *If your OpenGarage is in WiFi AP (Access Point) mode, the firmware update page is available at `http://192.168.4.1/update`.*
    * *On firmware 1.2.7 or later, a new or factory-reset device must have a device key first: fill in the WiFi setup page, including the device key, and click* **Submit**.
3. Click **Upload Firmware** (or **Submit** on older firmware).
4. Wait for completion and the device to restart. After upgrading from older firmware, reload the page to avoid using cached older pages.

### Troubleshooting
* **Firmware Corruption**: If the firmware upload fails and the device no longer boots, you'll need to re-flash the firmware using a [USB-serial programmer](https://opensprinkler.com/product/usb-programmer/).
* **Flash Memory Requirement**: Early OpenGarage units (v1.0, v1.1, v1.2, made before 2018) have only 2MB of flash memory. These cannot be upgraded to firmware 1.2.0 or later, which require 4MB. All newer versions (v1.3 and above) include 4MB flash and support the latest firmware.
* **Checking Flash Size**: If you are unsure how much flash memory is available on your OpenGarage, you can first update to firmware 1.1.3. After the update, open a browser and go to `http://<your_og_ip>/db`. This will display a JSON string. Look for the `flash_size` value: if it's `4194304`, you have 4MB of flash and can upgrade. If it is `2097152`, your device is not upgradeable to firmware 1.2.0 and beyond.
* **Factory Reset Warning**: Upgrading from firmware older than 1.2.0 to version 1.2.0 or later will **erase all settings** due to changes in the flash memory layout. Be sure to write down your configuration before proceeding.

---

### List of OpenGarage Firmwares

The release notes of each firmware can be found on [GitHub](https://github.com/OpenGarage/OpenGarage-Firmware/releases).

| Download | SHA-256 | Documentation |
|:---------|:--------|:--------------|
| [**`1.2.7.bin`**](assets/bins/og_1.2.7.bin) | [Checksum](assets/bins/og_1.2.7.bin.sha256) | [[Manual](1.2.7/manual.md)], [[API](1.2.7/api.md)] |
| [`1.2.6.bin`](assets/bins/og_1.2.6.bin) | [Checksum](assets/bins/og_1.2.6.bin.sha256) | [[Manual](1.2.6/manual.md)], [[API](1.2.6/api.md)] |
| [`1.2.5.bin`](assets/bins/og_1.2.5.bin) | [Checksum](assets/bins/og_1.2.5.bin.sha256) | [[Manual](1.2.5/manual.md)], [[API](1.2.5/api.md)] |
| [`1.2.4.bin`](assets/bins/og_1.2.4.bin) | [Checksum](assets/bins/og_1.2.4.bin.sha256) | [[Manual](1.2.4/manual.md)], [[API](1.2.4/api.md)] |
| [`1.2.3.bin`](assets/bins/og_1.2.3.bin) | | [Archive](archive.md) |
| [`1.2.1.bin`](assets/bins/og_1.2.1.bin) | | |
| [`1.2.0.bin`](assets/bins/og_1.2.0.bin) | | [Archive](archive.md) |
| [`1.1.3.bin`](assets/bins/og_1.1.3.bin) | | |
| [`1.1.2.bin`](assets/bins/og_1.1.2.bin) | | [Archive](archive.md) |
| [`1.1.1.bin`](assets/bins/og_1.1.1.bin) | | |
| [`1.1.0.bin`](assets/bins/og_1.1.0.bin) | | |
| [`1.0.9.bin`](assets/bins/og_1.0.9.bin) | | [Archive](archive.md) |
| [`1.0.8.bin`](assets/bins/og_1.0.8.bin) | | |
| [`1.0.7.bin`](assets/bins/og_1.0.7.bin) | | [Archive](archive.md) |
| [`1.0.6.bin`](assets/bins/og_1.0.6.bin) | | [Archive](archive.md) |
| [`1.0.5.bin`](assets/bins/og_1.0.5.bin) | | [Archive](archive.md) |
| [`1.0.4.bin`](assets/bins/og_1.0.4.bin) | | [Archive](archive.md) |
| [`1.0.3.bin`](assets/bins/og_1.0.3.bin) | | |

<br>To verify a downloaded firmware, save its `.bin` and checksum files in the same folder, then run `sha256sum -c og_1.2.7.bin.sha256` (or substitute the version you downloaded).



---
