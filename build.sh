#!/usr/bin/env bash
# Package only the four launcher files with an existing Tizen signing profile.
set -euo pipefail
cd "$(dirname "$0")"
profile=${1:?Usage: ./build.sh SIGNING_PROFILE}
version=$(python3 -c 'from xml.etree import ElementTree as ET; print(ET.parse("widget/config.xml").getroot().get("version"))')
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cp widget/{config.xml,index.html,art-103.png,start.js} "$stage/"
"${TIZEN:-tizen}" package -t wgt -s "$profile" -- "$stage"
mkdir -p dist
output="dist/ArtMode-$version.wgt"
install -m 0644 "$stage/ArtMode.wgt" "$output"
echo "Built $output"
