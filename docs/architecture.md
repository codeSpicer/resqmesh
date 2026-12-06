# Architecture and data flow

## Current MVP
Flutter report form performs a local transparent keyword triage, then posts to FastAPI. FastAPI repeats the baseline triage as the trusted server-side display label, stores the report in SQLite, and emits a WebSocket event. React dashboard polls and listens for WebSocket events. The route shown is metadata supplied by the sender/demo; it is not yet verified physical BLE telemetry.

## Target disconnected relay design
Sender app classifies locally and writes a signed/encrypted envelope to durable SQLite outbox. Nearby participating ResQMesh phones establish a BLE GATT session, exchange capability/protocol metadata, transfer chunks, validate integrity, store the envelope and return a hop receipt. A relay forwards when it encounters another eligible peer; a gateway with internet posts to `/api/messages/receive`. Backend receipt is the only state that confirms server delivery. ACKs propagate back on subsequent contacts.

## Envelope fields
message_id, protocol_version, ciphertext, nonce, sender_public_key_id, created_at, expires_at, priority, ttl, hop_count, visited_nodes, payload_hash, signature. Avoid embedding unnecessary personal information. Location is optional and user-controlled.

## Safety
AI output is advisory. Keep human verification visible. Avoid false delivery claims. TTL and deduplication prevent indefinite loops. Use rate limits, authentication, encryption, key rotation, replay protection and independent security review before any real deployment.
