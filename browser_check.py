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
            page.screenshot(path=Path(folder) / "review-3-queue.png", full_page=True)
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
            page.set_viewport_size({"width":1280, "height":1000})
            page.click("button:text-is('Accept repair')")
            page.wait_for_selector("input[name=estimate_day]")
            assert "Estimate required" in page.inner_text(".receipt")
            for day in ["2026-12-20", "2026-12-22"]:
                page.fill("input[name=estimate_day]", day)
                page.click(".estimate button")
                page.wait_for_selector(".finish")
                assert page.input_value("input[name=estimate_day]") == day
            page.fill("[name=diagnosis]", "Loose fitting")
            page.fill("[name=work_done]", "Adjusted fitting")
            page.fill("[name=fee]", "0")
            page.click(".finish button")
            page.wait_for_selector("text=Pickup summary")
            assert "$0.00" in page.inner_text(".inside")
            page.goto(url + "/inquiries/2")
            page.once("dialog", lambda dialog: dialog.accept())
            page.click("button:text-is('Decline')")
            page.wait_for_selector(".badge.declined")
            page.goto(url + "/calendar?month=2026-12")
            page.screenshot(path=Path(folder) / "review-3-calendar.png", full_page=True)
            page.click("[aria-label='2026-12-22 Estimated 1']")
            page.wait_for_selector("summary")
            assert page.locator("summary").count() == 1 and "BB-0003" in page.inner_text("summary")
        with server(path):
            page.goto(url + "/history")
            assert page.locator("summary").count() == 2
            page.click("#record-3 summary")
            assert "Adjusted fitting" in page.inner_text("#record-3")
            page.screenshot(path=Path(folder) / "review-3-history.png", full_page=True)
            page.click("#record-3 .permalink")
            page.wait_for_selector(".slip")
            assert "BB-0003" in page.inner_text(".slip")
            assert "$0.00" in page.inner_text(".slip")
            assert "Sam Lee" not in page.content() and "BB-0002" not in page.content()
            assert not page.locator("form").count()
            page.set_viewport_size({"width":960, "height":900})
            page.screenshot(path="review-4-receipt.png", full_page=True)
            page.emulate_media(media="print")
            assert not page.locator("nav").is_visible()
            assert not page.locator(".slip button").is_visible()
            assert page.locator(".slip").is_visible()
            assert page.pdf(format="Letter").startswith(b"%PDF")
            page.emulate_media(media="screen")
            print("PASS: isolated BB-0003 receipt after restart, zero fee, print layout and PDF generation")
            for route in ["/inquiries/3/receipt", "/history", "/calendar?month=2026-12", "/inquiries/3", "/"]:
                page.goto(url + route)
                for width in (1280, 960, 768, 390, 320):
                    page.set_viewport_size({"width":width, "height":844})
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (route,width)
            assert page.locator("summary").count() == 1
            print("PASS: acceptance, revised estimate, free repair, decline, filtered calendar, History after second restart and responsive pages")
        browser.close()
