## Firmware 1.2.7 API Reference

### 1. Overview
* Commands that control the device or change its settings require the device key, usually as `dkey=xxx`. <span class="hl">This now applies over OTC as well.</span>
* <span class="hl">Commands that make changes accept both GET and POST</span>, unless their section says otherwise. With GET, parameters go in the URL. With POST, send them all, including `dkey`, as a URL-encoded form in the request body. For `/cc`, `/clearlog`, `/resetall` and `/ad`, a POST with no `dkey` in its body still uses the URL parameters, so existing scripts keep working. For example: `curl -d 'dkey=xxx&click=1' http://devip/cc`.
* In the following, `devip` refers to the device's numeric IP address or its hostname, e.g. `mygarage.local`. For most commands, parameters are optional and the order of parameters does not matter.
* API replies normally use JSON, for example: `{"result":1}`. Some errors return an HTTP error code instead. Below is the list of API result codes:

|Code|Meaning|
|:---|:------|
|`0` |Operation failed (used by `/s2id_gen`; see its `message`)|
|`1` |Success|
|`2` |Unauthorized (e.g. missing device key or device key is incorrect)|
|`3` |Mismatch (e.g. new device key and confirmation key do not match)|
|`16`|Data Missing (e.g. missing required parameters)|
|`17`|Out of Range (e.g. value exceeds the acceptable range)|
|`18`|Data Format Error (e.g. provided data does not match required format)|
|`32`|Page Not Found (e.g. page not found or requested file missing)|
|`48`|Not Permitted (e.g. unsupported controller action)|
| <span class="hl"><code>64</code></span> | Firmware upload or settings save failed |

Some error replies include an `item` field naming the rejected parameter or explaining the failure.

---

#### What's New in This Firmware (1.2.7)

* <strong>Secure cloud connection.</strong> OTC can now use an encrypted connection (secure WebSocket). Devices upgraded from earlier firmware keep the plain connection, while new and factory-reset devices default to secure. The new <strong>Disable Secure WS</strong> option (<code>nossl</code>) controls this. See <a href="#10-cloud-connection">Cloud Connection</a>.
* <strong>First-use setup requires a user-set device key.</strong> New and factory-reset devices no longer run on the default key. Existing keys keep working after an upgrade. See <a href="#15-setup-apis">Setup APIs</a>.
* <strong>The device key is now required over OTC.</strong> The OTC token alone no longer allows door control, changing settings, clearing the log or factory reset. Reading status, options and logs still needs no device key.
* <strong>Self-contained web interface.</strong> All web interface files are now built into the firmware, so it no longer needs to load jQuery Mobile from the Internet. See <a href="#16-built-in-web-interface">Built-in Web Interface</a>.
* <strong>Security+ detection requires the device key.</strong> The exception is first-use setup. See <a href="#14-detect-security-protocol-ad">Detect Security+ Protocol</a>.
* <strong>Commands accept POST as well as GET.</strong> POST keeps the device key out of the URL and avoids URL length limits.
* <strong>WiFi compatibility mode.</strong> A new option (<code>wfg</code>) switches WiFi to 802.11g, for routers that have trouble with 802.11n.
* <strong>More diagnostics.</strong> <code>/db?verbose=1</code> now reports crash history, storage, WiFi and secure cloud status.
* <strong>Security+ 2.0 saves its rolling code across restarts</strong> and keeps the existing client ID.

<span class="hl">In the rest of this document, a green highlight or a green bar on the left marks what is new or changed in firmware 1.2.7.</span>

---

### 2. Get Controller Variables `/jc`
**Usage**: `http://devip/jc`

|Variable |Explanation |
|:--------|:---------- |
|`dist`   |Distance sensor value (unit: cm)|
|`sn2`    |Switch sensor value (present only if switch sensor is enabled)|
|<a id="jc_door"></a>`door`   |Door status (`0:closed; 1:open; 2:stopped (partially open); 3:closing; 4:opening; 5:unknown`)|
|`vehicle`|Vehicle status (`0:vehicle not detected; 1:detected; 2:unknown; 3:not available`)|
|`rcnt`   |Read count (increments every time sensor values are updated)|
|`fwv`    |Firmware version|
|`name`   |Device name|
|`mac`    |MAC address|
|`cid`    |WiFi chip ID|
|`rssi`   |WiFi signal strength (dBm)|
|`temp`   |temperature reading (Celsius), only if T/H sensor is enabled|
|`humid`  |humidity reading (relative percentage), only if T/H sensor is enabled|
|`secv`   |Security+ version (`2:v2.0; 1:v1.0; 0:None`)|
|`has_swrx`|Support for software RX (required for native support of Security+ 2.0/1.0)|
|`light`  |Light status (`0:off; 1:on`)|
|`lock`   |Remote lock status|
|`obstruct`|Obstruction sensor status|
|`nopenings`|Number of times the door has opened (available only if `secv=2`)|
|`pemu`   |Panel emulator status (`0:inactive; 1:active; 2:detecting`, available only if `secv=1`)|
|<code>door_valid</code>|Door status validity: 0 unknown/stale, 1 valid (Security+ 1.0/2.0).|
|<code>light_lock_valid</code>|Validity of light and remote-lock status: 0 unknown/stale, 1 valid (Security+ 1.0/2.0).|
|<code>obstruct_valid</code>|Obstruction status validity: 0 unknown/stale, 1 valid (Security+ 1.0/2.0).|
|<code>panel_status</code>|Panel detection/emulation description (Security+ 1.0 only).|
|<code>command_status</code>|Command progress/outcome description (Security+ 1.0 only).|
|<code>recovery_status</code>|Communication recovery description (Security+ 2.0 only).|
|<code>control_fault</code>|1 if control is disabled after a possible command failure, otherwise 0 (Security+ 2.0 only).|
| <code>cld</code> | Cloud option (<code>0:none; 1:retired Blynk (inactive); 2:OTC</code>) |
| <code>clds</code> | Cloud connection status (present only when <code>cld &gt; 0</code>); retired Blynk reports 0. For OTC: <code>0:not enabled; 1:unable to connect (displayed as connecting); 2:disconnected; 3:connected</code> |
| <span class="hl"><code>cloud_secure</code></span> | 1 if secure OTC is in use, otherwise 0 |
| <span class="hl"><code>cloud_tls_state</code></span> | Secure OTC state (<code>0:off; 1:ready; 2:insufficient memory; 3:waiting for time; 4:connecting; 5:connected; 6:failed</code>) |
| <span class="hl"><code>time_valid</code></span> | 1 if the device clock is synchronized, otherwise 0 |
| <span class="hl"><code>ui</code></span> | Version ID of the built-in web interface |
| <span class="hl"><code>secplus2_counter_fault</code></span> | 1 if Security+ 2.0 cannot safely send rolling codes (otherwise not present) |

<br>Security+ fields are present only when the corresponding protocol is selected. When status becomes stale, <code>door</code> reports `5` (`unknown`), while light, lock and obstruction keep their last known values, so check the <code>_valid</code> fields first.

---

### 3. Change Controller Variables `/cc`

**Usage** (<span class="hl">GET or POST</span>): `http://devip/cc?dkey=xxx&click=1`

Send one action per request; supported parameters are listed below. Result `1` means the request was accepted, not that the door has moved.

|Parameters |Meaning |
|:----------|:---------- |
| <span class="hl"><code>dkey</code></span> | Device key, required both locally and over OTC |
|`click`    |Toggle door|
|`close`    |Trigger door close action|
|`open`     |Trigger door open action|
|`reboot`   |Reboot the controller|
|`apmode`   |Reset the controller to WiFi AP mode (for reconfiguring WiFi setting)|
|`light`    |Toggle light. Supported only for Security+ 2.0/1.0. The only accepted value currently is `toggle`.|
|`lock`     |Toggle remote lock. Supported only for Security+ 2.0/1.0. The only accepted value currently is `toggle`.|

<br>In dry-contact and Security+ 1.0 modes, `open` and `close` issue a toggle when the requested direction is valid for the reported door state. Only Security+ 2.0 sends directional Open and Close commands.

**Examples:**

* `http://devip/cc?dkey=xxx&click=1`: toggle door
* `http://devip/cc?dkey=xxx&close=1`: request door close
* `http://devip/cc?dkey=xxx&reboot=1`: reboot device
* `http://devip/cc?dkey=xxx&light=toggle`: toggle light

---

### 4. Get Options `/jo`
**Usage**: `http://devip/jo`

<u>Underlined</u> values indicate factory default values.

|Variable |Explanation|
|:---------|:------------|
| `fwv` | Firmware version (read-only) |
| `has_swrx` | Native Security+ hardware capability (read-only, 0 or 1) |
| `mod` | Saved WiFi mode (read-only here): `169` AP, `42` station |
| `bas` | Status LED blink limit in status-read cycles (`0`: unlimited; maximum `99`) |
| `secv` | Security+ version (`0:None; 1:1.0; 2:2.0`); native Security+ requires v2.3+ hardware |
|<code>pem</code>|Security+ 1.0 panel emulation (<code>0:Auto</code>, default; <code>1:Disable</code>). Only configurable on v2.3+ hardware with Security+ 1.0 selected.|
|<code>s2id</code>|Security+ 2.0 client ID in hexadecimal (read-only)|
| `sn1` | Distance sensor (`sn1`) mounting type (<code><u>0:ceiling mount</u>; 1:side mount</code>)|
| `sn2` | Switch sensor (`sn2`) type (<code><u>0:none</u>; 1:normally closed; 2:normally open</code>) |
| `sno` | Sensor logic: door 'open' status is determined by: <code><u>0:use sn1 only</u>; 1:sn2 only; 2:sn1 AND sn2; 3:sn1 OR sn2</code>. This option has no effect for Security+ 2.0/1.0|
| `dth` | Door distance threshold (unit: `cm`, used to detect if the door is open). This option has no effect for Security+ 2.0/1.0|
| `vth` | Vehicle distance threshold (unit: `cm`, used to detect if a vehicle is present) |
| `riv` | Status and sensor check interval (unit: `second`, default is `1`) |
| `alm` | Sound alarm: <code>0:no alarm; <u>1:5-second alarm</u>; 2:10-second alarm</code>|
| `aoo` | Disable alarm on opening (<code><u>0:no</u>; 1:yes, i.e. alarm disabled</code>) |
| `lsz` | Log size (e.g. `50` means the controller keeps the most recent `50` records) |
| `tsn` | Temperature/humidity sensor type (<code><u>0:none</u>; 2:DHT11; 3:DHT22; 4:DS18B20</code>). Note that the previous `AM2320` type is no longer supported due to GPIO pin conflict with OpenGarage v2.3+ |
| `htp` | HTTP port (default `80`, range `80`–`65535`); <code>8080</code> is reserved for firmware updates and rejected with result <code>17</code> |
| `cdt` | Dry-contact relay pulse duration (unit: `ms`, default is `1000`) |
| `dri` | Distance reading interval (unit: `ms`, default is `500`) |
| `sfi` | Sensor filtering method (<code>0:median; <u>1:consensus</u></code>). Consensus averages the tightest five of seven readings if their spread meets <code>cmr</code>; otherwise the last accepted distance is retained. |
| `cmr` | Consensus margin for the consensus method (unit: `cm`, default is `10`) |
| `sto` | Sensor timeout handling option (<code><u>0:ignore</u>; 1:cap to maximum value</code>) |
| `ati` | Automation rule A time (unit: `minutes`): detect if the door is left open for longer than `ati` minutes |
| `ato` | Automation rule A option (`bit 0:notify; bit 1:auto-close`) |
| `atib` | Automation rule B time (unit: `UTC hour`, detect if the door is left open after hour `atib:00 UTC`) |
| `atob` | Automation rule B option (`bit 0:notify; bit 1:auto-close`) |
| `noto` | Choose notification events (`bit 0:door OPEN event; bit 1:door CLOSED event; bit 2:door STOPPED event`) |
| `usi` | Use static IP (<code><u>0:use DHCP</u>; 1:use static IP</code>). |
| `dvip`,<br>`gwip`,<br>`subn`,<br>`dns1` | Customizing device IP, gateway IP, subnet mask, and DNS IP in static IP mode. Effective only when `usi=1`|
| `name` | Device name (default is `My OpenGarage`) |
| <code>iftt_set</code> | 1 if an IFTTT key is stored, otherwise 0 (the key itself is not returned) |
| <code>wfr</code> | WiFi AP selection: <code>1</code> Automatic (default), <code>0</code> Off. Off retains automatic reconnection without AP selection or roaming. |
| `ssid` | SSID of the WiFi network this device is connected to |
| `mqen` | MQTT enable (<code><u>0:disabled</u>; 1:enabled</code>). Note: this option preserves other mqtt option values when temporarily disabling MQTT. |
| `mqtt` | MQTT server url (IP or domain name both allowed) |
| `mqpt` | MQTT port (default is `1883`) |
| `mqur` | MQTT server user name (if authentication is required) |
| `mqpw` | MQTT password (this variable is NOT shown in the result of `/jo`, but you can change it using the `/co` command in the [section below](#5-change-options-co).) |
| `mqtp` | MQTT topic (optional, if left empty it will use the Device name as the topic) |
| `emen` | [Email enable](../guides/email-notifications.md) (<code><u>0:disabled</u>; 1:enabled</code>) |
| `smtp` | SMTP server name (default is `smtp.gmail.com`) |
| `sprt` | SMTP server port (default is `465`) |
| `send` | Email sender (for authentication with the SMTP server) |
| <code>apwd_set</code> | 1 if an email app password is stored, otherwise 0 (the password itself is not returned) |
| `recp` | Recipient email (for receiving notification, may or may not be the same as the sender) |
| `ntp1` | Custom NTP server (optional; reboot to apply) |
| `host` | Custom Host name (used for the mDNS feature). For example, if `host=my_og`, you can access the device via its mDNS name `my_og.local/`) |
| <a id="jo_cld"></a><code>cld</code> | Cloud connection type (<code><u>0:none</u>; 2:OTC; legacy 1 is inactive</code>) |
| <code>auth_set</code> | 1 if an OTC token is stored, otherwise 0 (the token itself is not returned) |
| <span class="hl"><code>otcm</code></span> | OTC server (<code><u>0:default</u>; 1:custom</code>). See [Cloud Connection](#10-cloud-connection). |
| <span class="hl"><code>bdmn</code></span> | Custom OTC server name, used only if <code>otcm=1</code> |
| <span class="hl"><code>bprt</code></span> | Custom OTC server port, used only if <code>otcm=1</code> |
| <span class="hl"><code>nossl</code></span> | Disable secure WebSocket for OTC (<code><u>0:secure</u>; 1:plain</code>). Automatically set to 1 when upgrading from earlier firmware. |
| <span class="hl"><code>wfg</code></span> | WiFi compatibility mode (<code><u>0:802.11n</u>; 1:802.11g</code>). Turn it off and reboot before downgrading to earlier firmware. |
| <span class="hl"><code>kset</code></span> | 1 if a device key has been set, 0 if first-use setup is incomplete (read-only) |
| <span class="hl"><code>key_weak</code></span> | 1 if the device key does not meet the rules for new keys (read-only) |

---

### 5. Change Options `/co`

**Usage** (<span class="hl">GET or POST</span>): `http://devip/co?dkey=xxx&opn=opv`

* `opn` is an option name from the table above, and `opv` is its new value. Read-only options, `ssid` and `s2id` cannot be changed here. To change `s2id`, see [Regenerate Sec+ 2.0 Client ID](#12-regenerate-sec-20-client-id).
* To change the device key, provide both `nkey` (new key) and `ckey` (confirm key). <span class="hl">A new key must have 10–64 printable ASCII characters, with no leading or trailing spaces.</span>
* `name`, `mqtp`, `smtp`, `send`, `apwd`, `recp` and `ntp1` can have up to 64 bytes.
* <span class="hl">Use POST when changing many options at once.</span> On the local network, a GET request longer than about 1,000 characters returns HTTP 414.

#### Secrets and cloud options

* For `auth`, `apwd`, `iftt` and `mqpw`, an omitted or blank value keeps the stored secret.
* To erase a secret, send `clear_auth=1`, `clear_apwd=1`, `clear_iftt=1` or `clear_mqpw=1`. Turn off OTC before or when clearing its token.
* `cld` can be `0` (none) or `2` (OTC). OTC requires a token of at least 32 characters. <span class="hl">When turning OTC on, supply the token again even if one is stored.</span>

<br>**Examples:**

* <span class="hl"><code>devip/co?dkey=xxx&nkey=MyGarageKey123&ckey=MyGarageKey123</code></span>: change the device key
* `devip/co?dkey=xxx&dth=75`: set the door distance threshold to `75cm`
* <span class="hl"><code>devip/co?dkey=xxx&cld=2&auth=OT0123456789abcdef0123456789abcd&otcm=0&nossl=0</code></span>: turn on secure OTC with the default server (use your own token, then reboot)
* `devip/co?dkey=xxx&htp=8081&riv=2`: set the HTTP port to `8081` and the status check interval to `2` seconds
* `devip/co?dkey=xxx&ati=5&ato=3`: notify and auto-close if the door is left open for more than `5` minutes

Automation rule A works without WiFi. Rule B needs the device clock to be synchronized, and runs at most once per UTC day.

---

### 6. Get Logs `/jl`
**Usage**: `http://devip/jl`

| Variable | Explanation |
|:---------|:------------|
| `name`   | Device name |
| `time`   | Device time (UTC epoch time), or 0 before time synchronization |
| <code>uptime</code> | Device uptime in seconds, independent of time synchronization |
| `starttime`| Estimated boot time (UTC epoch time), or 0 before time synchronization |
| `ncols`  | Number of columns (`3` or `4` depending on if `sn2_value` is present in the log data)|
| `logs`   | Log data: an array of log entries, each in the format of `[time_stamp, door_status, distance_value, sn2_value]`. A <code>time_stamp</code> below 1577836800 was logged before time synchronization, and is the uptime in seconds plus one. `sn2_value` is only available if `sn2` is enabled.|

<span class="hl">The response no longer includes a Content-Length header, so read until the connection closes.</span>

---

### 7. Clear Logs `/clearlog`

**Usage** (<span class="hl">GET or POST</span>): `http://devip/clearlog?dkey=xxx`

Clears the entire log data.

---

### 8. Factory Reset `/resetall`

**Usage** (<span class="hl">GET or POST</span>): `http://devip/resetall?dkey=xxx`

Resets the controller back to factory default settings. WiFi will be restored to AP (Access Point) mode.

<span class="hl">After the reset, first-use setup requires setting a new device key.</span>

Factory reset also generates a new Security+ 2.0 client ID on the next setup. Reboot, OTA update and WiFi-only reset preserve the identity.

---

### 9. MQTT

To use MQTT features:

* Enable MQTT (set `mqen=1`) and provide server parameters (server url `mqtt`, port `mqpt`, user name `mqur` and password `mqpw` if using authentication).
* You may define a custom MQTT topic (`mqtp`). If left empty, the device name will be used as the topic. In the example below, the topic is referred to as `OGTOPIC`.
* Topics use the configured prefix exactly: `OGTOPIC/OUT/JSON` has no leading slash unless the prefix itself starts with one.
* To disable MQTT, set `mqen=0`, which preserves the other values, allowing you to easily switch between enabling and disabling MQTT without the loss of other parameters.

| Published Message | Explanation |
|:------------------|:------------|
|`OGTOPIC/OUT/NOTIFY`| Published upon changes in door status, including just `OPENED`, just `CLOSED`, or just `STOPPED`. |
|`OGTOPIC/OUT/STATUS`| Report device online/offline status. |
|`OGTOPIC/OUT/STATE` | Published every 15 seconds to report the current state, including `OPEN`, `CLOSED`, `STOPPED`. |
|`OGTOPIC/OUT/JSON`  | Published on door-state events and periodically (approximately every 15 seconds), with the same controller variables as [`/jc`](#2-get-controller-variables-jc). |

<br>**Subscribed Message**:

Publish commands with the MQTT <code>retain</code> flag off. Retained commands stored on your broker are ignored.

The controller subscribes to topic `OGTOPIC/IN/STATE` and accepts the following payload messages:

* `click`: Toggle door
* `close`: Trigger door close action
* `open` : Trigger door open action
* `togglelight`: Toggle light. Supported only for Security+ 2.0/1.0
* `togglelock`: Toggle remote lock. Supported only for Security+ 2.0/1.0

The `open` and `close` payloads have the same mode-dependent behavior as the [HTTP `/cc` actions](#3-change-controller-variables-cc).

---

### 10. Cloud Connection

The cloud connection type is defined by the [`cld` option](#jo_cld). OTC is the only supported cloud service. Local HTTP and MQTT remain available without cloud.

#### OTC (OpenThings Token)

OTC is based on our own [OpenThingsFramework (OTF) proxy](https://github.com/openthingsio). For token creation and device setup, see [Remote Access with OTC](../guides/remote-access-otc.md).

| Server mode | Secure (`nossl=0`) | Plain (`nossl=1`) |
|:------------|:-------------------|:-----------------|
| <span class="hl">Default (<code>otcm=0</code>)</span> | <code>ws.openthings.io:443</code> | <code>ws.cloud.openthings.io:80</code> |
| <span class="hl">Custom (<code>otcm=1</code>)</span> | Configured <code>bdmn:bprt</code>, encrypted | Configured <code>bdmn:bprt</code>, unencrypted |

<div class="changed" markdown="1">

* **Default values:** devices upgraded from earlier firmware keep the plain connection. New and factory-reset devices use the secure connection.
* **Time:** the secure connection requires the device to get the current time from an NTP server after each reboot.
* **Custom servers:** a secure custom server must support TLS 1.2 and have a certificate from a public authority that the firmware recognizes. Self-signed certificates are not supported.
* **No fallback:** if the secure connection fails, the device does not switch to plain by itself.

Reboot after changing these options. API clients should set both `otcm` and `nossl` explicitly.

</div>

Once connected, you can use the same **OpenGarage API** (this document) via the OTC cloud. The base URL is `https://cloud.openthings.io/forward/v1/token`. For example:

* `https://cloud.openthings.io/forward/v1/token/` returns the controller homepage, where `token` is the 32-character OTC token.
* `https://cloud.openthings.io/forward/v1/token/jc` returns [controller variables](#2-get-controller-variables-jc).
* `https://cloud.openthings.io/forward/v1/token/jl` returns [log data](#6-get-logs-jl).
* <span class="hl"><code>https://cloud.openthings.io/forward/v1/token/cc?dkey=xxx&click=1</code></span> toggles the door. The token does not replace the device key.

---

### 11. Debug `/db`

**Usage:** `http://devip/db`

Returns compact debug information. AP mode returns only `dist`, `fwv` and `has_swrx`; station mode returns the other fields below instead of `dist`.

| Field | Meaning |
|:------|:--------|
| `fwv` | Firmware version, e.g. 127 for 1.2.7 |
| `has_swrx` | Native Security+ hardware capability (0 or 1) |
| `dist` | Distance reading in centimeters |
| `rcnt` | Sensor/status read count |
| `name` | Device name |
| `mac` | Device MAC address |
| `mqtt_topic` | Runtime MQTT topic prefix |
| `devip` | Device IP address |
| `cid` | ESP8266 chip ID (not the Security+ client ID) |
| `rssi` | WiFi signal strength in dBm |
| `bssid` | Connected access point's MAC address |
| `build` | Firmware compilation date |
| `Freeheap` | Legacy free heap in bytes, cast to 16 bits; retained for compatibility |
| `flash_size` | Physical flash size in bytes |

<span class="hl"><code>http://devip/db?verbose=1</code> returns additional diagnostics, including crash history. For the list of fields, see <code>append_debug_details</code> in <a href="https://github.com/OpenGarage/OpenGarage-Firmware/blob/master/OpenGarage/main.cpp">main.cpp</a>.</span>

---

### 12. Regenerate Sec+ 2.0 Client ID

**Method:** `POST /s2id_gen`

Send the current device key as the **raw UTF-8 request body**, not a URL parameter or JSON object.

Security+ 2.0 must be selected, and the device must be idle. The device saves a new client ID and restarts. Other settings are preserved.

- Success: `{"result":1,"client_id":"0x…","message":"…"}`.
- Incorrect device key: `{"result":2}`.
- Wrong mode, busy device or storage failure: `{"result":0,"message":"…"}`.

---

### 13. Firmware Upload

**Method:** `POST http://devip:8080/update` (local network only, not available over OTC)

Send the `.bin` file (uncompressed, at most 1,044,464 bytes) as a multipart form field named `file`. Send the device key in the header `X-OG-Device-Key: hex:<encoded-key>`, where `<encoded-key>` is the key's UTF-8 bytes in lowercase hexadecimal.

| HTTP code | `result` | Meaning |
|:----------|:---------|:--------|
| `200` | `1` | Success; the device restarts |
| `200` | `2` or `64` | Unauthorized or upload failed |
| `401` | `2` | Missing or incorrect device key |
| <span class="hl"><code>403</code></span> | `48` | In setup mode, the device key has not been set or the setup window is about to end |
| `409` | `64` | Device busy; wait and retry |

If there is no reply, check the device before trying again.

Example using Bash, Python 3 and curl:

```sh
read -rsp 'Device key: ' OG_KEY; echo
OG_KEY_HEX=$(printf '%s' "$OG_KEY" | python3 -c 'import sys; print(sys.stdin.buffer.read().hex())')
curl --max-time 150 --config - --form 'file=@og_1.2.7.bin' http://devip:8080/update <<EOF
header = "X-OG-Device-Key: hex:$OG_KEY_HEX"
EOF
unset OG_KEY OG_KEY_HEX
```

---

<div class="changed" markdown="1">

### 14. Detect Security+ Protocol `/ad`

**Usage** (GET or POST): `http://devip/ad?dkey=xxx`

**WARNING:** the door may move during detection, so make sure the area is clear.

Detection takes up to about 15 seconds. It returns `{"version":2}`, `{"version":1}`, or `{"version":0}` if no supported protocol is found. It does not change the saved `secv` option. If the device is busy, it returns result `48`. The device key is required except during first-use setup.

</div>

---

<div class="changed" markdown="1">

### 15. Setup APIs

These are available only in setup (AP) mode, at `http://192.168.4.1`. Most users should use the built-in setup page instead.

| Request | Explanation |
|:--------|:------------|
| `POST /setup_key` | Set the first device key, sent as the raw request body. A new or factory-reset device needs this before connecting to WiFi. |
| `GET /js` | List detected networks. Add `?rescan=1` to start a new scan. |
| `GET /cc?dkey=xxx&ssid=…&pass=…` | Save WiFi settings and try to connect. Optional: `host`, `secv`, and the cloud options `cld` (`otc` or `none`), `auth`, `otcm`, `nossl`, `bdmn`, `bprt`. |
| `GET /jt?dkey=xxx` | Check the connection. `ip` is `0` until connected. |
| `POST /setup_finish` | Once connected, finish setup and restart. Send the device key as the raw request body. |
| `GET /setup_status` | Get the remaining setup time in seconds (`remaining_s`). |

Setup WiFi turns off after 30 minutes. To turn it back on, hold the button for about 5 seconds and release.

</div>

---

<div class="changed" markdown="1">

### 16. Built-in Web Interface

In station mode, `/`, `/vo` and `/vl` open the Home, Options and Log views of the web interface. All three return the same self-contained page, which uses the APIs above to get its data. Browsers can cache the page; when the `ui` value in `/jc` changes, reload it.

</div>
