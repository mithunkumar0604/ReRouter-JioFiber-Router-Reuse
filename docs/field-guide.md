# Testing an old JioFiber gateway

Use only equipment you own or have permission to test. Keep the spare away from production networks. No reset or firmware change is needed.

## A · Local reach and coverage

Follow the [quick check](../README.md). Keep the spare in one position and use the same client throughout. At each stop, stand still for one minute. Record visibility separately from successful association and a fresh local page load. If you lose the connection, record that outcome before moving on.

| Stop | Visible? | Joined? | Local page reloaded? |
| --- | --- | --- | --- |
| Near the spare | | | |
| Staircase bottom | | | |
| Midpoint | | | |
| Landing | | | |
| Target room | | | |
| Target area, second pass | | | |

If a different connection takes over, mark the internet check inconclusive. A repeater would need a reliable incoming link at the proposed installation point. Local reach alone cannot demonstrate repeater mode.

## B · Does LAN traffic reach Wi-Fi?

**Pending physical verification.** Skip this if the only available cables serve a working network. Use a separate test router with no internet uplink and a spare patch cable. Never borrow a live camera or broadband lead.

1. Verify the test router issues addresses to its own clients. Record its address range privately. Disconnect the test client.
2. Keep the Jio isolated. Confirm a management address outside the test pool, a way to regain access and a rollback plan. Stop if any are unclear.
3. Only on a spare with supported settings, ensure the Jio will not send competing DHCP or IPv6 router advertisements. If you cannot verify this, stop before connecting devices.
4. Connect one LAN port on each box with one cable. Leave fibre disconnected. Join the Jio Wi-Fi on a test client with alternative network paths disabled. Obtain a fresh lease.
5. Confirm the test router issued the lease and its local page is reachable. Disconnect the cable and repeat the reachability check. Loss of reachability is the expected control. Reconnect once to confirm recovery.
6. Disconnect the bench and restore the spare's original settings. Report only the outcomes.

A successful result supports local LAN-to-Wi-Fi bridging. Internet access, WAN routing and wireless repeating are three separate claims.

## C · Can the USB port serve media?

Use an empty spare drive with a small original JPEG. Leave personal files off it. Insert it into the isolated gateway. Decline any format prompt. Check the normal storage menu, then use a compatible player on the same Wi-Fi if media sharing is already enabled. Record detection, listing and opening separately. Eject through the device UI if available, otherwise power the idle spare down before removal. A successful playback test says nothing about USB internet.

## Share a minimal result

Open [report.html](../report.html) locally after downloading it. Choose only observations you made. Copy the preview into a hardware issue after reviewing it. You can also use the issue form directly.
