#!/usr/bin/env python3
"""Wi-Fi Scanner Menu Bar App — uses rumps to live in the macOS menu bar."""

import queue
import threading

import rumps
import CoreLocation
from wifi_scan import scan, filter_and_sort, signal_bar


class WifiScannerApp(rumps.App):
    def __init__(self):
        super().__init__("WiFi", icon=None, title="📶")
        self.menu = [
            rumps.MenuItem("Scan Now", callback=self.on_scan),
            None,  # separator
        ]
        # Scans run on a worker thread; results come back through this queue
        # and are applied to the menu on the main thread by _drain_results.
        self._results = queue.Queue()
        self._scan_lock = threading.Lock()
        self._scanning = False
        # Request location permission (required for SSID visibility)
        self._loc_mgr = CoreLocation.CLLocationManager.alloc().init()
        self._loc_mgr.requestWhenInUseAuthorization()
        # Run an initial scan on launch
        self.on_scan(None)

    @rumps.timer(300)  # auto-refresh every 5 minutes
    def auto_scan(self, _):
        self.on_scan(None)

    def on_scan(self, _):
        # Skip if a scan is already running, so scans never overlap.
        with self._scan_lock:
            if self._scanning:
                return
            self._scanning = True
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        try:
            networks = scan()
            results = filter_and_sort(networks)
            self._results.put(("ok", results))
        except Exception as e:
            self._results.put(("error", str(e)))
        finally:
            with self._scan_lock:
                self._scanning = False

    @rumps.timer(0.5)  # main-thread poll: AppKit menus must be touched on the main thread
    def _drain_results(self, _):
        try:
            while True:
                kind, payload = self._results.get_nowait()
                if kind == "error":
                    rumps.notification("WiFi Scanner", "Scan failed", payload)
                else:
                    self._update_menu(payload)
        except queue.Empty:
            pass

    def _update_menu(self, results):
        top = results[:5]

        # Clear old network entries (keep "Scan Now" and separator)
        for key in list(self.menu.keys()):
            if key not in ("Scan Now", None):
                del self.menu[key]

        if not top:
            self.menu.add(rumps.MenuItem("No suitable networks found"))
            return

        for n in top:
            bar = signal_bar(n["RSSI"])
            label = f"{bar}  {n['SSID']}  ({n['RSSI']} dBm)  [{n['Security']}]"
            self.menu.add(rumps.MenuItem(label))

        count = len(results)
        self.menu.add(None)  # separator
        self.menu.add(rumps.MenuItem(f"{count} networks passed filters"))


if __name__ == "__main__":
    WifiScannerApp().run()
