#!/usr/bin/env bash
# One-time Flutter Android scaffolding + config for ResQMesh.
# Run from the repo root or mobile/:  bash mobile/setup_android.sh
#
# It:
#   1. Runs `flutter create .` to generate android/ (and ios/) without touching lib/.
#   2. Adds the INTERNET permission and enables cleartext HTTP (the demo uses
#      plain http to the laptop) in the main AndroidManifest.
#
# Re-running is safe: edits are guarded so they are applied only once.
set -euo pipefail

cd "$(dirname "$0")"

if ! command -v flutter >/dev/null 2>&1; then
  echo "ERROR: 'flutter' not found on PATH. Install the Flutter SDK first." >&2
  exit 1
fi

echo ">> Running flutter create (keeps existing lib/, pubspec.yaml)..."
# Safety net: back up our hand-written code in case `flutter create` regenerates
# template files (it should not, but we never want to lose lib/).
TMP_BACKUP="$(mktemp -d)"
cp -R lib "$TMP_BACKUP/lib"
cp pubspec.yaml "$TMP_BACKUP/pubspec.yaml"

# --project-name must be a valid dart package id; keep it in sync with pubspec.
flutter create . --project-name resqmesh --platforms=android,ios >/dev/null

# Restore if create altered them.
if ! diff -rq lib "$TMP_BACKUP/lib" >/dev/null 2>&1; then
  echo "   WARNING: flutter create modified lib/; restoring our sources."
  rm -rf lib && cp -R "$TMP_BACKUP/lib" lib
fi
if ! diff -q pubspec.yaml "$TMP_BACKUP/pubspec.yaml" >/dev/null 2>&1; then
  echo "   WARNING: flutter create modified pubspec.yaml; restoring."
  cp "$TMP_BACKUP/pubspec.yaml" pubspec.yaml
fi
rm -rf "$TMP_BACKUP"

MANIFEST="android/app/src/main/AndroidManifest.xml"
if [ ! -f "$MANIFEST" ]; then
  echo "ERROR: $MANIFEST not found after flutter create." >&2
  exit 1
fi

# 1) INTERNET permission (release builds do not include it by default).
if ! grep -q 'android.permission.INTERNET' "$MANIFEST"; then
  # Insert right after the opening <manifest ...> tag.
  python3 - "$MANIFEST" <<'PY'
import re, sys
path = sys.argv[1]
s = open(path).read()
if 'android.permission.INTERNET' not in s:
    s = re.sub(r'(<manifest[^>]*>)', r'\1\n    <uses-permission android:name="android.permission.INTERNET"/>', s, count=1)
open(path, 'w').write(s)
print("   added INTERNET permission")
PY
fi

# 2) Cleartext HTTP for the LAN demo.
if ! grep -q 'usesCleartextTraffic' "$MANIFEST"; then
  python3 - "$MANIFEST" <<'PY'
import re, sys
path = sys.argv[1]
s = open(path).read()
if 'usesCleartextTraffic' not in s:
    # Add the attribute to the existing <application ...> tag.
    s = re.sub(r'<application(\s)', r'<application android:usesCleartextTraffic="true"\1', s, count=1)
open(path, 'w').write(s)
print("   enabled usesCleartextTraffic")
PY
fi

echo ">> Done. Verify with:"
echo "   grep -E 'INTERNET|usesCleartextTraffic' $MANIFEST"
echo "Then: flutter pub get && flutter run"
