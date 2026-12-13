"""Local behavior gate for the fictional telescope invitation. Run from its worktree."""

from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def verify(browser, width, height, touch):
    context = browser.new_context(
        viewport=dict(width=width, height=height),
        is_mobile=touch,
        has_touch=touch,
        reduced_motion="reduce",
        accept_downloads=False,
    )
    page = context.new_page()
    page.set_default_timeout(3000)
    errors = []
    page.on("pageerror", lambda err: errors.append("page error"))
    page.on("popup", lambda popup: errors.append("popup"))

    def route(request):
        if request.request.url != "https://fixture.invalid/":
            errors.append("external request")
            request.abort()
            return
        request.fulfill(
            content_type="text/html; charset=utf-8",
            body=Path("index.html").read_text(encoding="utf-8"),
            headers={
                "Content-Security-Policy": (
                    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                    "img-src data:; sandbox allow-scripts"
                )
            },
        )

    context.route("**/*", route)
    page.goto("https://fixture.invalid/")
    output = page.locator("#answer")
    expect(output).to_have_attribute("aria-live", "polite")
    expect(output).to_have_text("Choose a session")
    for key, answer in (
        ("early", "7:20 PM · Arrive 7:10 PM"),
        ("late", "8:40 PM · Arrive 8:30 PM"),
        ("early", "7:20 PM · Arrive 7:10 PM"),
    ):
        button = page.locator(f"button#{key}")
        expect(button).to_be_visible()
        if touch:
            button.tap()
        else:
            for _ in range(8):
                if page.evaluate("id => document.activeElement.id === id", key):
                    break
                page.keyboard.press("Tab")
            expect(button).to_be_focused()
            page.keyboard.press("Enter")
        expect(output).to_be_visible()
        expect(output).to_have_text(answer)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    context.close()
    assert not errors, errors
    print(width, "touch" if touch else "keyboard", "early, late and back passed")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for args in [(375, 812, True), (1280, 820, False), (320, 720, True), (768, 1024, True)]:
            verify(browser, *args)
        browser.close()
