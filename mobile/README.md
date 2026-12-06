# ResQMesh mobile — Android setup and verification

The Flutter app source lives in `lib/`. The `android/` (and `ios/`) folders are
generated from a template because they are toolchain/version specific. Generate
them once with the setup script:

```bash
cd mobile
bash setup_android.sh      # runs `flutter create .` + sets INTERNET + cleartext HTTP
flutter pub get
```

`setup_android.sh` is idempotent and only touches `android/app/src/main/AndroidManifest.xml`
to add:

- `<uses-permission android:name="android.permission.INTERNET"/>` (release builds omit it by default)
- `android:usesCleartextTraffic="true"` on `<application>` (the demo uses plain http to the laptop)

## Files

```
lib/
  main.dart                     app entry, settings/outbox bootstrap, resume-retry
  config.dart                   defaults (API key, sender id, limits)
  theme.dart                    Material 3 theme + priority colors
  models/outbox_message.dart    message + delivery state
  services/
    settings_service.dart       server URL / API key storage (shared_preferences)
    api_client.dart             /api/health and /api/messages/receive
    outbox_service.dart         offline queue, persistence, auto-retry
  screens/
    compose_screen.dart         compose + send + outbox list
    settings_screen.dart        URL/key/sender + Test Connection
```

## Verify on a real phone (cannot be done in CI without a device)

1. `flutter pub get` then `flutter run` on a device connected to the same
   hotspot as the laptop running `./run.sh`.
2. Open Settings, set Server URL to the URL printed by the server
   (e.g. `http://192.168.1.5:8000`), keep API key `demo-key`, tap **Test connection**
   → expect "Connected successfully."
3. Type "Two people are trapped on the second floor" and Send.
   → status chip shows **Delivered**, priority **CRITICAL**; dashboard shows it live.
4. **Offline test:** turn the phone's Wi-Fi off, Send another message.
   → status shows **Queued** with an error line. Turn Wi-Fi back on.
   Within ~10s (or on app resume) it flips to **Delivered** automatically.
5. **Negation test:** send "there is no fire spreading, we are safe".
   → server priority **ROUTINE** (no keywords matched).
6. **Wrong key test:** set API key to `wrong`, Send → after retries the row shows
   "Wrong API key (401). Fix it in Settings." Fixing the key + retry delivers it.
