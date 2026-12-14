"""End-to-end test for the advanced stats panel in the real browser."""
import os
from uuid import uuid4

from playwright.sync_api import sync_playwright, expect

BASE_URL = os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


def test_calculation_report_in_browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
        try:
            context = browser.new_context()
            page = context.new_page()
            username = "report_" + uuid4().hex[:12]
            email = username + "@example.com"
            password = "SecureReport#2026"

            registration = page.request.post(BASE_URL + "/register", data={
                "username": username, "email": email, "password": password,
            })
            assert registration.status == 201

            page.goto(BASE_URL + "/login.html")
            page.locator("#email").fill(email)
            page.locator("#password").fill(password)
            page.locator("#loginButton").click()
            expect(page).to_have_url(BASE_URL + "/dashboard.html")

            expect(page.locator("#reportTotal")).to_have_text("0")
            page.locator("#a").fill("20")
            page.locator("#b").fill("5")
            page.locator("#type").select_option("Add")
            page.locator("#saveButton").click()
            expect(page.locator("#reportTotal")).to_have_text("1")
            expect(page.locator("#reportAverage")).to_have_text("25")
            expect(page.locator("#reportMostUsed")).to_have_text("Addition")

            page.locator("#refreshReport").click()
            expect(page.locator("#reportTotal")).to_have_text("1")

            page.once("dialog", lambda dialog: dialog.accept())
            page.locator("#history tr").first.get_by_role(
                "button", name="Delete", exact=True,
            ).click()
            expect(page.locator("#reportTotal")).to_have_text("0")
            expect(page.locator("#reportMostUsed")).to_have_text("None yet")
            context.close()
        finally:
            browser.close()
