"""Optional browser test. Run with Playwright and Chrome installed."""
import os
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

url = "http://127.0.0.1:5183"


@contextmanager
def server(path):
    command = "from app import create_app; create_app().run(port=5183)"
    process = subprocess.Popen([sys.executable, "-c", command],
                               env=dict(os.environ, BENCH_DB=str(path)))
    try:
        for _ in range(50):
            if process.poll() is not None:
                raise RuntimeError("Test server could not start")
            try:
                with urlopen(url, timeout=.5):
                    break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError("Server timeout")
        yield
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        path = Path(folder) / "desk.sqlite"
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width":1280, "height":1000})
        page.set_default_timeout(4500)
        with server(path):
            page.goto(url)
            for rider, kind, issue in [("Jo Park","road","Chain slips on hills"),
                                       ("Sam Lee","other","Front tire loses air"),
                                       ("Alex Kim","city","Wheel noise")]:
                page.fill("#rider", rider)
                page.check(f"input[value={kind}]")
                if kind == "city":
                    page.fill("#model","Metro 3")
                    page.fill("#preferred_day","2026-12-21")
                    page.click(".save")
                    page.wait_for_selector("#problem-error")
                    assert page.locator("#problem:focus").count() == 1
                    assert page.locator("summary").count() == 2
                page.fill("#problem", issue)
                page.click(".save")
                page.wait_for_selector(".receipt")
            assert page.inner_text(".receipt h2") == "BB-0003"
            page.reload()
            assert page.locator("summary").count() == 3
            page.screenshot(path="review-2.png", full_page=True)
        with server(path):
            page.goto(url)
            page.fill("[name=q]", "BB-0003")
            page.keyboard.press("Enter")
            page.wait_for_url("**/?q=BB-0003*")
            assert page.locator("summary").count() == 1
            page.locator("summary").focus()
            page.keyboard.press("Enter")
            assert "Wheel noise" in page.inner_text(".inside")
            for width in [1280, 768, 390, 320]:
                page.set_viewport_size({"width":width, "height":844})
                assert page.locator(".search button").bounding_box()["height"] < 50, width
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            print("PASS: browser intake, invalid form focus, refresh, process restart, tag lookup, keyboard expansion, widths 1280/768/390/320")
        browser.close()
