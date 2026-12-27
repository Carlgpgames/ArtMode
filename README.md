# ArtMode

<img src="widget/art-103.png" width="88" height="88" align="right" alt="ArtMode launcher icon">

ArtMode is a shortcut to the built-in Samsung Art app on compatible Tizen TVs. Open **ArtMode** from the TV's app list to go straight to the artwork, even when Samsung's own shortcut is missing from the home screen.

[Download the latest WGT](https://github.com/Carlgpgames/ArtMode/releases/latest) · [Installation](#installation) · [Build from source](#build-from-source)

## Compatibility

The original launcher was tested on a **Samsung QE65QN800BTXXH (QN800B, 2022)**. The TV must already have the Samsung Art app installed and allow other apps to launch it. Availability may vary by model, firmware and region. This package cannot add Art Mode to a TV that lacks the underlying app.

The launcher calls `org.tizen.art-app` once when it becomes visible. It exits after the handoff. Samsung's app handles artwork selection, picture controls and any account or subscription requirements. The launcher makes no network requests, stores no credentials and requires no server. It sends no commands to audio equipment.

## Installation

1. Download **ArtMode-1.0.3.wgt** from [Releases](https://github.com/Carlgpgames/ArtMode/releases/latest) to your phone. Choose the WGT file under **Assets**.
2. Connect your phone and TV to the same network. Set up the TV for developer installation as directed by Apps2Samsung.
3. In **Apps2Samsung**, select the TV, open the downloaded WGT and follow the signing and installation prompts. Use a signing profile authorized for your TV.
4. Open **ArtMode** on the TV. Once Samsung's Art app opens, use its controls to choose artwork.

For updates, keep the same author signing profile. This release retains the launcher ID `KArtMode01.ArtMode` and package ID `KArtMode01`. If installation fails, check the signing profile and device authorization before removing an existing installation.

### If the artwork does not appear

Press **OK** to retry or **Back** to close the launcher. A missing app message means the TV could not find the launch target. A permission error means the TV refused the launch. If the request times out after eight seconds, wait for the TV to finish starting and try again.

## Build from source

Use Bash, Python 3 and the Tizen Studio CLI with Samsung TV support and a configured signing profile. Put `tizen` on your PATH or set `TIZEN` to its full executable path.

```sh
./build.sh YOUR_SIGNING_PROFILE
```

The build copies the four files in `widget/` into a temporary directory and produces a signed WGT in `dist/`. Keep your certificates and signing passwords outside this repository.

### Test the package

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python tests/launcher.py dist/ArtMode-1.0.3.wgt
```

The tests compare the packaged files with the source and use a simulated Tizen API in Chromium to check launch timing, handoff, retry, timeout, access errors, Back and offline operation. They cannot establish compatibility with a particular TV.

## Distribution

The author grants Apps2Samsung permission to distribute ArtMode versions 1.0.2 and 1.0.3 through its community catalog and TV-Store, including repackaging and signing the widget for installation on users' TVs. The launcher is free. Its original easel icon is included in [SVG format](design/art.svg).

This is an independent project with no affiliation to Samsung. Samsung's Art app and artwork are not included. Samsung trademarks belong to their respective owners.
