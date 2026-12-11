## Firmware 1.2.7 User Manual

OpenGarage is a fully open-source product. Hardware and software details are all published at the [OpenGarage GitHub repository](https://github.com/opengarage). For additional details, video tutorials, technical support, and user forum, visit [https://opengarage.io](https://opengarage.io).

<div class="changed" markdown="1">

### What's New in Firmware 1.2.7?

* **Secure cloud connection**: OpenGarage can now connect to OpenThings Cloud (OTC) using an encrypted (secure WebSocket) connection. New and factory-reset devices use it by default. Devices upgraded from earlier firmware keep the unencrypted (plain WebSocket) connection, and you can [switch to the secure connection](#2-integration-tab) at any time.
* **Set your own device key**: first-time setup now asks you to set a device key, instead of using the previous default. Devices upgraded from earlier firmware keep their existing key.
* **Self-contained web interface**: all web pages are now stored on the device, so your browser no longer needs Internet access to load jQuery Mobile.
* **More reliable Security+ 2.0**: OpenGarage now remembers its rolling code after a restart or power loss. This fixes an issue where some openers stopped responding to OpenGarage.
* **Improved WiFi setup**: rescan for networks and see the device's IP address and hostname before restarting. For security, setup WiFi stays on for only 30 minutes.
* **Log graph**: the log page now includes an interactive graph of door status and distance.
* **Button beeps**: when you hold the pushbutton, beeps now indicate which action it will trigger.
* **WiFi compatibility mode**: a new option for routers that have trouble with 802.11n.

### Using Home Assistant?

The stock firmware is already supported by Home Assistant (HA) through its built-in OpenGarage integration. Our alternative [ESPHome firmware](https://github.com/OpenGarage/OpenGarage-ESPHome) provides native HA support with additional features. Both options are described in [Step 6](#step-6-browser-mobile-app-and-smart-home-integration).

### Using Apple Home?

For native Apple Home support, use the alternative [HomeKit firmware](https://github.com/OpenGarage/OpenGarage-HomeKit), described in [Step 6](#step-6-browser-mobile-app-and-smart-home-integration).

</div>

<hr class="double">

### Hardware Setup

!!! warning "OpenGarage is **not waterproof**"
    If installing outdoors, place it inside a **waterproof enclosure**.

OpenGarage has a built-in ultrasonic distance sensor for detecting door status and car presence, a pushbutton, and a microUSB connector for power.

![OG Hardware](../1.2.4/images/og_hardware.jpg){: .center }

#### Step 1: Locate Door-Button Terminals

![Opener Terminals](../1.2.4/images/opener_terminals.jpg){: .center }

On **your garage opener's motor unit**, locate the terminals that connect to the **wall button** (also called console or door control). OpenGarage communicates with the opener through these terminals. Most openers have **four** terminals:

  * Two for the **wall-button** — typically colored <span class="hl_red">Red</span> (Signal) and <span class="hl_white">White</span> (Ground). These are the ones OpenGarage connects to.
  * Two for the **safety sensor** — typically colored <span class="hl_gray">Gray</span> (Signal) and <span class="hl_white">White</span> (Ground).

If you are unsure, or your terminals don't have these colors: simply identify which terminals are connected to your existing wall button, or refer to your opener’s user manual.

#### Step 2: Wiring

![OG Terminals](../1.2.4/images/og_terminals.jpg){: .center_wider }

OpenGarage v2.x has four integrated screw terminals. Flip the device over to identify the terminals on the back:

* The **bottom** two connect to your opener's **wall-button** terminals. These are **required**.
* The **top** two are optional: they can be connected to a magnetic switch sensor.

Use the two-wire cable from your OpenGarage package to connect the **bottom** two screws to your opener's **wall-button** terminals identified in Step 1 above:

  * On OpenGarage **v2.0–2.2**, the terminals are labeled **Door Button Wire1** and **Door Button Wire2**. They are **non-polarized**, so can be connected in either orientation.
  * On OpenGarage **v2.3+**, they are labeled <span class="hl_red">**Red/Pink (CTRL)**</span> and <span class="hl_white">**White/Green (GND)**</span> respectively. These are <u>**polarized**</u>:
      * **CTRL** must go to your opener's <span class="hl_red">Red</span> (Signal) terminal
      * **GND** must go to your opener's <span class="hl_white">White</span> (Ground) terminal.
      * The included cable uses Pink and Green for internal wire colors. Use **Pink as Red**, and **Green as White**. If using your own cable, they are typically colored Red and White.
    !!! warning "Voltage Compliance"
        v2.3+ is designed primarily for **LiftMaster, Chamberlain, and Craftsman** brands, which operate their wall-buttons at 12VDC. If you plan to use it with other brands, make sure your wall-button terminals output **DC only**, and **below 20 VDC**. Applying AC voltage or DC voltage above 20V can permanently damage the v2.3+ circuit. Use v2.2 instead.

To connect the wires:

![Screw Wiring](../1.2.4/images/screw_wiring.jpg){: .center_wider }

  * Loosen the screws on the bottom two terminals.
  * Strip the wire ends to an appropriate length. Then insert the stripped copper wire through the enclosure hole.
  * Using tweezers, a small screwdriver, or needle-nose pliers, wrap the wire **around the screw at least one full turn**.
  * Tighten the screw securely.
  * Repeat for the second terminal.
  * Trim any excess wire to ensure it doesn't touch nearby solder joints.
  * Finally, strip the other ends of the cable and insert them into your opener's wall-button terminals, following the color guide.


#### Step 3: Mounting

The best location to mount OpenGarage is on the **ceiling**, with the distance sensor facing down. The ideal position depends on how the device senses the door status:

* **For OpenGarage v2.0–2.2**, or **v2.3+ with Security+ set to `None`**: The device uses the distance sensor to detect the door's open status. Therefore, position the device so it has an **unobstructed view of** your garage **door** when it's **open**, and the top of your **car** when the door is **closed**.
    * <u>**NOTE**</u>: When the door is open, the car status is unavailable, as the door blocks the sensor's view of the car.

![Mounting NoSecurity+](../1.2.4/images/og_mounting_nosecurity+.jpg){: .center_wider }

* **For OpenGarage v2.3+** with **Security+ set to `2.0` or `1.0`**: The device obtains the door status directly via the Security+ protocol. The distance sensor is used solely for detecting car presence. Therefore, position the device such that it has an **unobstructed view of your car** at all times, regardless of the door's position.
    * <u>**NOTE**</u>: Car status remains available whether the door is open or closed.

![Mounting Security+](../1.2.4/images/og_mounting_security+.jpg){: .center_wider }

!!! warning "**Areas to Avoid**"
    Do **NOT** mount the device directly above or too close to the metal garage door rail or chain. These objects can interfere with distance sensor readings.

Once you've chosen a good location, use **screws** or **strong double-sided tape** to mount the device securely.

<hr class="double">

### Software Setup

This section walks you through powering on your OpenGarage, connecting it to your WiFi network, and accessing its web interface for the first time.

#### Step 1: Power-Up and AP Mode

* Plug a microUSB cable into the device and connect it to a USB power adapter.

* The first time it powers on (or after a WiFi/factory reset), the device creates an open WiFi Access Point (AP) named `OG_` followed by the last six hexadecimal characters of its MAC address. For example: `OG_67FA8A`. Use your phone, tablet, or computer to find this network and connect to it.

#### Step 2: WiFi Configuration

![WiFi Configuration](screenshots/1_wifi.png){: .center style="width:400px" }

* After connecting to the `OG_` network, you will be prompted to "Sign In".
    * If you don't see this prompt or "Sign In" page, open a web browser and go to `192.168.4.1`.
* Follow the on-screen instructions (see the screenshot above):
    * **WiFi Network**: Select your WiFi network and type its password. If it's not listed, click the refresh button &#x21BB; to scan again, or select **Enter manually** to type its SSID.
    * **Host Name** *(Optional)*: Enter a custom hostname (e.g. `myog`). This makes it easy to access the device later using a domain name like `http://myog.local`.
    * **Security+ Version** *(Optional, OpenGarage v2.3+ only)*: If you have wired your v2.3+ to your garage opener, click **Detect** to automatically detect the Security+ protocol version. **Make sure the door's path is clear**, as the door may move during detection. This option is hidden on OpenGarage v2.2 and earlier as they do not natively support Security+.
    * **Cloud Connection** *(Optional)*: If you already have an OTC token (see [Cloud Connection](#step-5-cloud-connection)), select **Use OTC token** and enter it. Otherwise, select **No, configure later**.
    * <span class="hl">**Set a Device Key**</span>: Choose your own device key, 10 to 64 characters long. You will need it to control the door and change settings, so make sure to remember it. If you are only changing WiFi on a device that already has a key, enter your **Existing Device Key** instead.
* Click **Submit**. Once the device has connected to your WiFi, the page shows its **IP address** and **Hostname**. Write down either one, then click <span class="hl">**Finish WiFi Setup**</span>. The device plays a short tune and restarts in WiFi **Client Mode**.

!!! note
    For security, the setup WiFi turns off after **30 minutes**. If you didn't finish WiFi setup in time, you can power cycle OpenGarage to turn it back on.

#### Step 3: Access the Device Locally on Your Network

Now that OpenGarage is connected to your home network, you can access it locally using its device IP or hostname.

* Open a browser on a smart device or computer that is connected to the same home WiFi network as OpenGarage, and enter the device IP or hostname.
* **Device Key**: To perform certain actions like triggering the door or changing settings, you need to enter the device key you set during setup.

    !!! info "Upgraded From Previous Firmware?"
        Your device key remains the same. If you never changed it, it is the old default: `opendoor`. We recommend [changing it](#3-advanced-tab) to your own key.

    If you forget your device key, you need to [factory reset](#step-4-button-actions) the device.

<p></p>

**Finding the Device IP**: If you forgot the device IP or it has changed, there are several ways to find it:

* Check your router's **Client List**: Log in to your WiFi router's administration page and look for a list of connected devices. The OpenGarage should appear there with its assigned IP address.
* **mDNS**: If you entered a custom **Host Name** during WiFi configuration (e.g. `myog`), you can access it using the mDNS name `http://myog.local/` (i.e. the host name followed by `.local/`). If you left the host name empty, it uses the default host name, which is `OG_` followed by the last six hexadecimal characters of its MAC address (same as AP-mode SSID). In the example above, it will be `http://OG_67FA8A.local/`.
* **Audible IP**: Press and hold the onboard pushbutton until you hear **one beep**, then release. The device will beep out its IP address using tones (see [Button Actions](#step-4-button-actions) below).

#### Step 4: Button Actions

The pushbutton on OpenGarage has several useful functions depending on how long you press it. As you hold it, the device beeps to tell you which action will happen when you release it:

* **Trigger Door Action**: Tap and release right away (no beep) to toggle the door, similar to a wall button. Dry-contact mode pulses the relay; Security+ mode sends a protocol command.
* **Report IP**: Hold until you hear **one beep** (about 1 second) and release → the device IP is reported as sequences of rising notes, pauses, and high-pitched tones for dots. For example: `192.168.1.10` is beeped out as a `C4` (the leading `1`), followed by a pause; then sequence `C4, C#4, D4...` continuously until `G#5`, indicating digit `9`, followed by a pause; then `C4, C#4` and pause, indicating `2`; then a high-pitched tone, indicating a dot; and so on. Count the number of notes in each sequence to determine the digit.
* **Reset to AP Mode**: Hold until you hear **two beeps** (about 5 seconds) and release → resets the device to WiFi AP Mode. This allows you to reconfigure WiFi without losing your device key, other settings and log data.
* **Factory Reset**: Hold until you hear **three beeps** (about 10 seconds) and release → resets the device back to factory default. This erases all settings and data (including the device key), restoring the device to its original state.

#### Step 5: Cloud Connection

To control and monitor your OpenGarage remotely from anywhere, set up an **OTC** (OpenThings Cloud) token. Refer to the **[Remote Access with OTC guide](../guides/remote-access-otc.md)** for detailed instructions.

#### Step 6: Browser, Mobile App, and Smart Home Integration

* **Browser Access**
    * OpenGarage provides a [built-in web UI](#built-in-web-interface) accessible directly from any browser using the device's local IP or hostname.
    * Remote access via browser is also supported through the OTC cloud connection using the [OTC base url](api.md#10-cloud-connection).
* **Web App**
    * A lightweight [**OpenGarage Web App**](https://raysfiles.com/og/og_devices.html) is available for conveniently managing **multiple OpenGarage devices**. It supports both local access (via device IP) and remote access (via OTC), and runs entirely in your browser — no installation required.
    * You can bookmark the link or use **Add to Home Screen** to install it as a standalone app.
* **Native App**
    ![OpenGarage App Icon](https://raysfiles.com/og/og_web_512.png){ align=right width=100 }
    * The official **OpenGarage Web** app is available for installation in both the [iOS App Store](https://apps.apple.com/us/app/opengarage-web/id6758858574) and [Google Play Store](https://play.google.com/store/apps/details?id=io.opengarage.app). It provides a native app interface for door control, status, and multiple device management.
* **Home Assistant Integration**
    * Home Assistant includes a built-in [OpenGarage integration](https://www.home-assistant.io/integrations/opengarage/) for the stock firmware. It provides door control, vehicle presence and distance readings, and optional temperature/humidity readings.
    * For more native Home Assistant integration with additional features such as Security+ opener light and remote lock, use the alternative [ESPHome-based OpenGarage firmware](https://github.com/OpenGarage/OpenGarage-ESPHome). Installing it replaces the stock firmware.
* **Apple Home Integration**
    * The alternative [HomeKit firmware](https://github.com/OpenGarage/OpenGarage-HomeKit) adds OpenGarage directly to Apple Home, without a bridge or cloud account. An Apple TV or HomePod can serve as a home hub for remote access, automations, and notifications. Installing it replaces the stock firmware.
* **API and MQTT**
    * OpenGarage exposes a simple, well-documented [HTTP API](api.md) as well as MQTT support. You can use these to write custom scripts, integrate with third-party apps, or connect through any MQTT client.

<hr class="double">

### Built-in Web Interface

#### Homepage

![Homepage](screenshots/2_home.png){: .center }

The homepage displays a real-time overview of your device's status including:

* **Door** status
* **Vehicle** detection status
* **Distance** sensor value
* **Switch** sensor state (*if enabled*)
* **Obstruction** sensor status (*Security+ 2.0/1.0 only*)
* **Panel Emulation** mode (*Security+ 1.0 only*)
* **WiFi Signal** strength
* **Cloud** connection status
* **Temperature/Humidity** sensor readings (*if enabled*)

You can also perform several key operations including:

* **Open/Close/Toggle door**
* **Reboot**
* **Reset WiFi**
* **Clear Log**
* **Toggle Light and Remote Lock** (*Security+ 2.0/1.0 only*)
    * After a click, the switch is temporarily disabled while waiting for confirmation (up to four seconds). If confirmation does not arrive, it returns to the last reported state and shows a message; it does not automatically retry. Unknown light/lock status keeps the controls disabled until fresh status arrives.

All of these actions require the **Device Key**, <span class="hl">both locally and remotely</span>. For convenience, the key is cached in your browser and can be cleared by clicking the ✖ icon next to it.

The homepage also provides navigation links to **Options** <span class="hl">(<svg class="inline-icon" viewBox="0 0 24 24" role="img" aria-label="gear icon"><path d="M9.9 5.0L10.1 2.2L13.9 2.2L14.1 5.0L17.0 6.7L19.5 5.4L21.5 8.7L19.1 10.4L19.1 13.6L21.5 15.3L19.5 18.6L17.0 17.3L14.1 19.0L13.9 21.8L10.1 21.8L9.9 19.0L7.0 17.3L4.5 18.6L2.5 15.3L4.9 13.6L4.9 10.4L2.5 8.7L4.5 5.4L7.0 6.7Z"/><circle cx="12" cy="12" r="2.8"/></svg> on the top left)</span>, **View Log** <span class="hl">(<svg class="inline-icon" viewBox="0 0 24 24" role="img" aria-label="list icon"><path d="M9 6h11M9 12h11M9 18h11"/><g fill="currentColor" stroke="none"><circle cx="4.5" cy="6" r="1.5"/><circle cx="4.5" cy="12" r="1.5"/><circle cx="4.5" cy="18" r="1.5"/></g></svg> on the top right)</span>, **Firmware Update**, and the **User Manual**.

#### Edit Options

Editing any option requires the Device Key, <span class="hl">both locally and remotely</span>. Some options take effect only after a reboot — these are marked `[effective after reboot]`. The options are divided into three tabs:

##### 1. Basic Tab

![Basic Tab](screenshots/4_options_basic.png){: .center }

* **Device Name**: A custom name shown on the homepage.
* **Distance Sensor**: How the device is mounted:
    * **Ceiling Mount** (default): The most common use, where the device is mounted on the ceiling with the ultrasonic distance sensor facing down.
    * **Side Mount**: For roll-up doors or when ceiling mount is not feasible: mount the device on the side of the door facing outward.
* **Security+ Version**: Available only on **OpenGarage v2.3+** and applies to **LiftMaster, Chamberlain, and Craftsman** brands. You can typically identify the version by the color of the **Learn** button or **antenna wire** on the motor unit:
    * **2.0**: <span class="hl_yellow">**Yellow**</span>
    * **1.0**: <span class="hl_purple">Purple</span>, <span class="hl_orange">Orange</span>, or <span class="hl_red">Red</span>
    * **None**: <span class="hl_green">Green</span>, or any brand not listed above
    * **Detect**: If you're unsure of your version, click **Detect** to automatically probe and select the correct type.

    !!! danger
        The detection can take up to 15 seconds, and **the door may activate or move** during this time. Ensure the door's path is clear before proceeding.

    !!! warning "Note on Security+ 1.0"
        In **Security+ 1.0** mode, the device can **emulate a smart wall panel** by sending rapid probing signals needed to obtain door status (unless an existing smart wall panel is detected). This disables traditional, non-smart wall-buttons. If this restriction is undesirable, set Security+ to `None`. Security+ 2.0 systems do not require panel emulation.

* **Panel Emulate** (Security+ 1.0 only): **Auto** (default) detects an existing smart wall panel and otherwise emulates one. **Disable** never emulates a panel; use it only when a compatible smart panel is already connected. Without one, door status and Security+ controls may remain unavailable. The change takes effect when you submit the options.
* **Client ID** (Security+ 2.0 only): Shows the current client ID. **Regenerate Sec+ 2 Client ID** creates a new ID and restarts OG, preserving WiFi and other settings. The button is available after Security+ 2.0 is saved. Use it only if your opener stops responding to OpenGarage.

* **Door Threshold**: Distance (in `cm`) used to determine if the door is open.
    * Set it larger than the distance from the ceiling to the door when fully open, but smaller than the ceiling-to-car distance.
    * Example: if the distance from ceiling to the fully-open door is 30 cm, set the threshold to `50 cm` to provide a reliable margin.
    * This option is <u>only available</u> if **Security+ Version** is **None**. For Security+ 2.0/1.0, the door status is obtained from the Security+ protocol and not by the distance sensor.
* **Car Threshold**: Distance (in `cm`) used to determine if a car is detected. Set it to `0` to disable.
    * Set it larger than the ceiling-to-car distance, but smaller than ceiling-to-ground distance.
    * The diagram below illustrates how to set the Door and Car thresholds.

![Set Thresholds](../1.2.4/images/set_thresholds.jpg){: .center }

* **Status Check Interval**: How often (in `seconds`) the device checks all sensors. Default: `1`.
* **Click Time**: Duration (in `ms`) the relay is held when triggered in dry-contact mode. Default: `1000 ms`.
* **Switch Sensor**: (<u>only available</u> if **Security+ Version** is **None**) Configure an optional magnetic sensor (connected between pin `G04` and `GND`) for door detection. Options:
    * **Normally Closed**: most common type; switch is closed/shorted when door is closed
    * **Normally Open**: switch is open when door is closed

* **Sensor Logic**: (<u>only available</u> if **Security+ Version** is **None**) If a switch sensor is enabled, you can define how the distance and switch sensors together determine the door status:
    * Distance Sensor Only
    * Switch Sensor Only
    * Distance `AND` Switch — door considered open only if both sensors report open
    * Distance `OR` Switch — door considered open if either reports open

* **T/H Sensor** `[effective after reboot]`: Select the type of optional temperature/humidity sensor (requires soldering). Supported sensors:
    * DHT11/DHT22 (data pin on `G04`)
    * DS18B20 (data pin on `G04`, requires `10 kΩ` pull-up resistor)
    * The sensor must be powered by `VCC` (3.3 V) and `GND`

    !!! info
        Because `G04` is a shared pin for sensors, it can be assigned to **either** a switch sensor **or** a temperature/humidity sensor, but **NOT both simultaneously**.

* **Sound Alarm**: Set the duration for the audible alarm before OG-initiated web, app, or API door actions. A short press of OG's physical button bypasses this alarm.
    * Includes an option to disable the alarm specifically for door opening.
* **Log Size**: Number of log records to retain.
    * After changing, go to the homepage and click **Clear Log** for it to take effect.

##### 2. Integration Tab

![Integration Tab](screenshots/5_options_integration.png){: .center }

**<u>NOTE</u>:** Stored secret fields below are left blank when you reopen this page. Leave them blank to keep the current value, enter a new value to replace it, or use the corresponding Clear control to remove it. Disable cloud before clearing its token.

* **Enable OTC Cloud Connection** `[effective after reboot]`: Check this option to enable OTC and enter the **Cloud Token**. Uncheck it to disable cloud access.
    * **Cloud Server**: Keep **Default** unless you run your own OTC server. If so, select **Custom** and enter its server name and port.
    * <span class="hl">**Disable Secure WS**</span>: Leave this unchecked to use secure WebSocket, which encrypts the device's connection to the cloud (recommended). Check it to use plain (unencrypted) WebSocket. Devices upgraded from earlier firmware have this checked by default; uncheck it to switch to secure WebSocket.
    * Secure WebSocket needs the current time from the Internet. If the homepage shows **OTC — waiting for time**, check that your network allows NTP, or set an **NTP Server** in the [Advanced tab](#3-advanced-tab).

* **Enable MQTT**: Enable MQTT communication by providing the MQTT server URL, port, credentials (optional), and a custom MQTT topic.
    * If topic is left blank, the device name is used.
    * Send MQTT commands with the MQTT publish flag `retain` disabled (`retain: false`). This flag tells the broker whether to store a message for future subscribers. Stored retained commands are ignored when OG reconnects.

* **Enable Email Notifications**: Set up email notifications by providing an SMTP server, credentials, and recipient address.
    * For detailed instructions, refer to the [Setting Up Email Notifications guide](../guides/email-notifications.md).
    * When using secure WebSocket, it is normal for the cloud to briefly disconnect while an email notification is being sent. Plain WebSocket is not affected.

    !!! note
        Check the MQTT and email settings carefully. Incorrect settings can prevent MQTT connections or email delivery.

    !!! tip "Optional: Push Notifications"
        To receive dedicated push notifications beyond email, use a service like [Pushover](https://pushover.net). Sign up for Pushover and use its unique email gateway address as the recipient in your **Email** settings.


* **IFTTT Key**: Webhook service key for IFTTT integration.
    * Create an [IFTTT](https://ifttt.com/) account, search "Webhook" service and create a key, then copy your key here. You can then create **applets** triggered by the `opengarage` event name, with SMS, email, or push notification as the action. The notification message is passed via parameter `value1`. See [Using OpenGarage with IFTTT](../guides/using-opengarage-with-ifttt.md) for illustrated instructions.

* **Choose Notification Events**: Select which events generate notifications. Applies to Email, IFTTT, and MQTT.

* **Automation**: Set up rules to automatically notify you or close the door if it has been left open beyond a certain amount of time, or past a specific UTC time.
    * Time is in UTC, as the controller does not know your local timezone. Example: to close at 6 PM local (UTC-4), set 22 (6 PM + 4 h = 22 UTC).
    * A minimum 5-second sound alarm is enforced before auto-close.

##### 3. Advanced Tab

![Advanced Tab](screenshots/6_options_advanced.png){: .center }

* **Read Interval** `[effective after reboot]`: Time (in `ms`) between ultrasonic distance sensor readings. Default: `500 ms`.
    * Increasing this value can help reduce noise.

* **Sensor Filter** method:
    * **Median**: Use median of the last 7 readings.
    * **Consensus**: Select the five readings with the smallest spread from the last seven, and average them if their range `(max–min) ≤ margin`. Otherwise retain the last accepted distance. **Margin** defines the range tolerance (default: `10 cm`).
    * If Consensus fails often, increase margin (e.g. `20 cm`) or switch to Median filter.

* **Distance Timeout**: How to handle ultrasonic sensor timeout:
    * **Ignore** (default): Ignore invalid readings to reduce noise.
    * **Cap** at the maximum which is `450 cm`.

* **Stop Blink After**: Number of status-check blinks before the onboard LED stops blinking. Set to `0` to keep blinking. This does not disable sensing or control.

* **HTTP Port** `[effective after reboot]`: Custom web server port (default: `80`). Port `8080` is reserved for firmware updates.

* **Hostname** `[effective after reboot]`: Custom local hostname.
    * If left blank, defaults to the WiFi AP name (refer to [WiFi configuration](#step-2-wifi-configuration)).
    * Allows access via `http://<hostname>.local/` instead of numeric IP.

* **NTP Server** `[effective after reboot]`: Custom time server. If blank, OG uses `time.google.com`, `time.cloudflare.com`, and `time.windows.com`.

* **WiFi AP Selection**: **Automatic** (default) selects the strongest available access point for your network name and can move to a better one if the signal stays weak. This is useful for mesh networks or multiple access points sharing the same WiFi network name (SSID). **Off** disables AP selection and roaming; automatic reconnection still works.

* <span class="hl">**WiFi compatibility mode (802.11g)**</span> `[effective after reboot]`: Off by default. Turn it on if you have WiFi problems, such as random restarts, with certain routers. Do not use it if your router only accepts 802.11n. Turn it off and reboot before downgrading to earlier firmware.

* **Use Static IP** `[effective after reboot]`: Manually assign a fixed IP instead of DHCP.
    * Requires manual entry of **Device IP**, **Gateway IP**, **Subnet**, and **DNS1**.

* **Change Device Key**: Check this option to set a new device key. It must be 10 to 64 characters long.

<hr class="double">

### Firmware Update

Follow the [Firmware Update Instructions](../index.md#firmware-update-instructions).

<hr class="double">

### Links and Resources

* [OpenGarage Homepage](https://opengarage.io/)
* [OpenGarage GitHub Repository](https://github.com/opengarage)
* [OpenGarage Documentation](https://opengarage.github.io/OpenGarage-Firmware/)
* [OpenGarage Blog Post](https://rayshobby.net/introducing-opengarage/)


<hr class="double">
