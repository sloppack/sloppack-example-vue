"""Smoke-test one built demo in a real headless browser."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import threading
import unittest
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright

DIST = Path(__file__).resolve().parents[1] / "dist"


class DemoSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(  # noqa: E731
            *args, directory=str(DIST), **kwargs
        )
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.playwright = sync_playwright().start()
        executable = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
        options = {"headless": True}
        if executable:
            options["executable_path"] = executable
        cls.browser = cls.playwright.chromium.launch(**options)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def test_slider_updates_art_and_svg_download_is_valid(self):
        page = self.browser.new_page()
        page.goto(f"http://127.0.0.1:{self.server.server_port}/")
        svg = page.locator("svg")
        before = svg.inner_html()
        page.locator("input[type=range]").press("ArrowRight")
        page.wait_for_function(
            "previous => document.querySelector('svg').innerHTML !== previous", arg=before
        )
        self.assertNotEqual(before, svg.inner_html())
        with page.expect_download() as pending:
            page.locator("#save").click()
        download = pending.value
        xml = ET.parse(download.path()).getroot()
        self.assertTrue(xml.tag.endswith("svg"))
        self.assertGreater(len(xml), 0)
        page.close()


if __name__ == "__main__":
    unittest.main()
