"""Offline iOS app source-and-workflow contract tests.

These assertions do not pretend to run a physical iPhone or exercise WebKit UI.
The macOS workflow performs an actual simulator-target compilation separately.
"""
import plistlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SWIFT = ROOT / "ios/PonteDom/ContentView.swift"
PROJECT = ROOT / "ios/project.yml"
PLIST = ROOT / "ios/PonteDom/Info.plist"
WEB = ROOT / "index.html"


class IOSReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.swift = SWIFT.read_text(encoding="utf-8")
        cls.project = PROJECT.read_text(encoding="utf-8")
        cls.plist = plistlib.loads(PLIST.read_bytes())
        cls.web = WEB.read_text(encoding="utf-8")

    def test_is_webkit_shell_not_false_native_claim(self):
        self.assertIn("import SwiftUI", self.swift)
        self.assertIn("import WebKit", self.swift)
        self.assertIn("WKWebView", self.swift)
        self.assertIn("UIViewRepresentable", self.swift)

    def test_primary_url_is_current_mobile_demo(self):
        self.assertIn('https://thebestjob.github.io/app-pontedom/', self.swift)
        self.assertIn('https://adriatica-backend.onrender.com', self.web)

    def test_secure_navigation_and_external_browser(self):
        self.assertIn('if scheme != "https" && scheme != "about"', self.swift)
        self.assertIn('UIApplication.shared.open(url)', self.swift)
        self.assertIn('host != "thebestjob.github.io"', self.swift)
        self.assertEqual(self.plist["NSAppTransportSecurity"]["NSAllowsArbitraryLoads"], False)

    def test_retry_and_navigation_gestures(self):
        self.assertIn("browser.reload()", self.swift)
        self.assertIn("allowsBackForwardNavigationGestures = true", self.swift)
        self.assertIn("websiteDataStore = .default()", self.swift)

    def test_project_deployment_and_bundle(self):
        self.assertIn('iOS: "16.0"', self.project)
        self.assertIn("PRODUCT_BUNDLE_IDENTIFIER: pl.pontedom.app", self.project)

    def test_translation_navigation_exists_in_shared_web_app(self):
        # The app is a WebKit wrapper; actual UI switching needs an iOS device test.
        for value in ("pl", "en", "it"):
            self.assertIn(value, self.web)

    def test_real_app_does_not_claim_to_embed_main_pontedom_domain(self):
        # Explicit regression risk: iOS and Android currently load different hosts.
        self.assertNotIn('homeURL = URL(string: "https://pontedom.pl/")', self.swift)


if __name__ == "__main__":
    unittest.main()
