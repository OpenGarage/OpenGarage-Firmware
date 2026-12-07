# Secure OTC connections (1.2.7 development)

Secure WebSocket (WSS) encrypts the device's connection to OTC and verifies the
server's certificate. Secure cloud requires a working time source: the device
must obtain the current time through NTP after each restart before it connects.
Allow NTP requests and replies through your network, or configure a reachable
local NTP server in the device's options. A router is not necessarily an NTP
server.

While time is unavailable, the homepage shows **OTC — waiting for time**. Local
access and local control remain available. Check the configured NTP server and
your network's NTP restrictions if this message persists.

Fresh setup uses secure WebSocket by default for the official OTC relay.
Upgrading from 1.2.6 keeps plain WebSocket for both official and custom relays.
To opt in, clear **Disable Secure WS** in Edit Options, save, and reboot.
Later updates preserve the saved choice. If you reset Wi-Fi and configure the
official relay again, this box starts unchecked. Check it to keep plain WebSocket.

The firmware does not use its build date as the current time and does not
automatically fall back to an unencrypted connection.

The cloud settings offer **Disable Secure WS** to turn off secure WebSocket for the cloud connection.
Save and reboot after changing it. Plain WebSocket does not provide transport
encryption. For the default OTC service, the firmware selects the appropriate
server and port. With **Custom**, configure the server and port yourself; the
checkbox selects security, and the port number does not select it.

The OpenGarage app sends the device key to the OTC forwarding server in the
`/cc` command URL. The server operator can read the key, and request logs may
retain it. When adding a custom server or pasting a forwarding URL, check that
the hostname belongs to a service you trust with the device key.

Secure custom servers must support TLS 1.2, present a certificate valid for the
configured hostname and current time, and send the intermediate certificates
needed to reach a root in this firmware's selected store. Use a DNS hostname.
Private/self-signed CAs and arbitrary public CAs outside that store are not
supported. The device has no user CA-upload or certificate-check bypass.
The USERTrust RSA/ECC roots are intentionally excluded because of their upcoming
TLS retirement. Older custom-server chains that require them must be renewed or
configured to reach a supported root, such as Sectigo R46/E46.

Certificates and trust policy can change. The store version/hash in verbose
`/db` identify the installed catalog. Roots are maintained through firmware
updates; the device does not download browser revocation lists or root updates.
If secure cloud becomes unavailable, use local access to check time and server
settings or install updated firmware. The one-click updater downloads through
your browser and uploads locally, so it can recover a device whose own cloud
certificate store is outdated. Disabling secure WebSocket is an explicit choice
that removes transport encryption, never an automatic recovery action.

During an email notification, a secure cloud connection is temporarily closed
and reconnects afterward to keep memory available for email. Plain WebSocket
connections are left connected. Reconnecting may briefly delay the main loop,
including physical-button handling. Local network service can also pause while
email or TLS connection work runs.
