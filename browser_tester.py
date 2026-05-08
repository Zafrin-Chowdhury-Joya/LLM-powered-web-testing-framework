from playwright.sync_api import sync_playwright


class BrowserTester:

    def __init__(self, url):
        self.url = url

    def run_dynamic_tests(self):

        results = {}

        with sync_playwright() as p:

            browsers = {
                "chromium": p.chromium,
                "firefox": p.firefox,
                "webkit": p.webkit
            }

            viewports = {
                "mobile": {"width": 375, "height": 812},
                "desktop": {"width": 1920, "height": 1080}
            }

            for browser_name, browser_type in browsers.items():

                browser = browser_type.launch(headless=True)

                results[browser_name] = {}

                for view_name, viewport_size in viewports.items():

                    context = browser.new_context(
                        viewport=viewport_size
                    )

                    page = context.new_page()

                    report = {
                        "browser": browser_name,
                        "view": view_name,
                        "performance": [],
                        "accessibility": [],
                        "forms": [],
                        "visual": []
                    }

                    try:

                        # Start timer
                        start_time = page.evaluate("performance.now()")

                        # Navigate
                        page.goto(self.url)

                        # End timer
                        load_time = page.evaluate("performance.now()") - start_time

                        # Performance check
                        if load_time > 3000:

                            report["performance"].append(
                                f"Slow Load Time: {round(load_time)}ms"
                            )

                        # Screenshot
                        screenshot_name = f"{browser_name}_{view_name}.png"

                        page.screenshot(path=screenshot_name)

                        # Main screenshot for LLM
                        if browser_name == "chromium" and view_name == "desktop":

                            page.screenshot(path="page_screenshot.png")

                        # Form detection
                        forms = page.locator("form").count()

                        if forms == 0:

                            report["forms"].append(
                                "No forms detected on page."
                            )

                        # Accessibility check
                        images_without_alt = page.locator(
                            "img:not([alt])"
                        ).count()

                        if images_without_alt > 0:

                            report["accessibility"].append(
                                f"Found {images_without_alt} images missing Alt text"
                            )

                        # Visual check
                        body_text = page.locator("body").inner_text()

                        if len(body_text.strip()) < 20:

                            report["visual"].append(
                                "Possible blank or broken page detected."
                            )

                    except Exception as e:

                        report["performance"].append(str(e))

                    context.close()

                    results[browser_name][view_name] = report

                browser.close()

        return {
            "cross_browser": results
        }