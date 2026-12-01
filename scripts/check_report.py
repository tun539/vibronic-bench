"""Exercise the generated static report with Chromium. Pass a path or a public URL."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="?", default="docs/index.html")
    parser.add_argument("--chromium", help="Optional system Chromium executable")
    args = parser.parse_args()
    url = args.report if args.report.startswith("https://") else Path(args.report).resolve().as_uri()
    with sync_playwright() as playwright, TemporaryDirectory() as tmp:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(url)
        page.get_by_label("Reference label budget").select_option(label="12 labels")
        expect(page.locator("#metric")).to_have_text("0.18")
        page.get_by_role("button", name="Label efficiency").click()
        expect(page.get_by_role("heading", name="Error versus label budget")).to_be_visible()
        page.get_by_role("button", name="Vibronic dynamics").click()
        page.get_by_label("Coupling strength").select_option(label="0.00 eV")
        expect(page.locator("#metric")).to_have_text("1.000")
        page.get_by_text("Inspect plotted values", exact=True).click()
        expect(page.locator("tbody tr")).to_have_count(201)
        with page.expect_download() as download:
            page.get_by_role("button", name="Export run").click()
        output = Path(tmp) / "report.json"
        download.value.save_as(output)
        assert json.loads(output.read_text())["system"] == "Molecular hydrogen"
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
