# Setup WiFi and recovery in firmware 1.2.7

Upgrading preserves your existing device key, even if it is shorter than the current minimum. To replace it, open **Edit Options → Advanced → Change Device Key**. Choose 10–64 printable ASCII characters with no leading or trailing spaces.


The open setup WiFi is set to close after 30 minutes per setup session.
Connecting a phone, keeping the page open or submitting requests does not extend
that window. Some operations are refused shortly before it ends so they have
time to finish. Shutdown occurs when the main loop next runs; a request still
finishing can briefly delay it.

After you submit WiFi settings, the setup page shows the device’s home IP address
and its `.local` hostname, including the web port if you changed it. Make a
note of either address, then tap **Restart on home Wi-Fi**. Rejoin your home
network and open that address. If the setup page reloads before you finish,
enter your device key and tap **Check saved connection** to see the addresses again.

At expiry, WiFi shuts down and the device stays in setup mode, even if a network
is saved. Expiration does not save settings, restart the device or switch to
station mode. The key and saved WiFi settings remain intact. Only successful
WiFi setup makes the normal transition to station mode.

To correct WiFi settings, hold the device button for about **5 seconds**, then
release it **before 10 seconds**. Rejoin its setup WiFi and enter the existing
device key. This WiFi-only reset preserves the key; a factory reset is not needed.
Holding the button longer than 10 seconds instead requests a factory reset.

While holding the button, short beeps mark the available action:

- One beep after 0.8 seconds: release to hear the IP address.
- Two quick beeps after 4.5 seconds: release to reopen setup WiFi.
- Three quick beeps after 9.5 seconds: release to factory-reset.

Each marker sounds once per hold; the action happens only on release. Markers
are suppressed during a door warning, an IP announcement or an active firmware
upload. Release after the two-beep marker, before the three-beep marker, for a
WiFi-only reset.

Expiration leaves WiFi off and the LED toggling
every two seconds. The same button gesture reopens setup.
