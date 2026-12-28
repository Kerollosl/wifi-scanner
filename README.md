# WiFi Scanner

A macOS menu bar app, written in Python, that lists nearby Wi-Fi networks using Apple's CoreWLAN framework. It lives in the menu bar (no Dock icon), scans on launch, every five minutes and on demand with Scan Now. The same scanner also runs as a terminal command and as a Raycast script.

## Requirements

macOS, Python 3, and location permission (macOS needs it to show network names).

```sh
pip install py2app rumps pyobjc-framework-CoreWLAN pyobjc-framework-CoreLocation
```

## Run

```sh
python wifi_menubar.py   # menu bar app
python wifi_scan.py      # print the five strongest networks in the terminal (skips enterprise and weak ones)
```

## Build the .app

```sh
python setup.py py2app   # writes dist/WiFi Scanner.app
```

## Files

| File | Purpose |
|---|---|
| `wifi_menubar.py` | Menu bar app (rumps) |
| `wifi_scan.py` | Scanning, filtering and table output; falls back to the `airport` command if CoreWLAN is not available |
| `wifi-scan-raycast.py` | Raycast script command (its interpreter and import paths are hard-coded to a local install) |
| `setup.py` | py2app build configuration |
