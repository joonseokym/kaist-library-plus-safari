#!/bin/sh
# Copies the files the extension runs (same list as pack.sh) into
# safari/web-extension/, the folder the Xcode project bundles, and adapts
# the copy for Safari (see adapt.py). Run it after changing any extension
# file, before building in Xcode.
set -e
cd "$(dirname "$0")/.."
out=safari/web-extension
rm -rf "$out"
mkdir -p "$out"
cp manifest.json background.js blocked.js bridge.js clicker-guard.js clicker.js content.js kaibook.js launch.js ui.css LICENSE "$out"/
cp -R icons app "$out"/
find "$out" -name .DS_Store -delete
python3 safari/adapt.py "$out"
echo "$out"
