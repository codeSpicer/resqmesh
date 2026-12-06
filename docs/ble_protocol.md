# BLE relay protocol — design specification, NOT implemented

> This document is future work. No BLE code exists in this repository.
> The demo is phone → HTTP → laptop → dashboard (see README).

- Service UUID and characteristic UUIDs must be assigned and versioned before implementation.
- Discovery advertises only a short protocol identifier and rotating opaque node identifier; do not broadcast incident text.
- GATT handshake negotiates protocol version, capabilities, available storage and battery policy.
- Transfer envelope metadata first, then bounded payload chunks with sequence numbers and integrity hash.
- Receiver validates signature/authentication, expiry, TTL, duplicate message ID and payload hash before durable storage.
- Receiver sends STORED ACK only after commit to local storage. Sender retains its copy until an appropriate delivery/replication policy permits deletion.
- Relay scheduler selects CRITICAL, URGENT, ROUTINE while adding age-based fairness to prevent starvation.
- Gateway uploads and waits for backend receipt; only then mark server-delivered.
- Reconnect/retry uses exponential backoff with jitter. Expired messages are not forwarded.

Android and iOS background BLE behavior differs. The first physical demo should run participating apps in the foreground and test each supported phone/OS combination.
