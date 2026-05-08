from collector import DataCollector
from browser_tester import BrowserTester
from lighthouse_runner import LighthouseRunner
from llm_agent import generate_bug_report
from report_generator import generate_html_report
from load_tester import LoadTester

target_url = "https://othoba.com"

print(f"--- Starting Quality Assessment for {target_url} ---")

# 1. Static Analysis
print("[1/4] Running Static Analysis (Links, Security)...")
collector = DataCollector(target_url)
static_data = collector.run_static_checks()

# 2. Lighthouse Analysis
print("[2/4] Running Lighthouse (Core Web Vitals)...")
lh = LighthouseRunner(target_url)
lighthouse_data = lh.run()

# 3. Load Testing
print("[3/4] Running Load Testing...")
load = LoadTester("test-plans/load_test.jmx")
load_data = load.run()

# 4. Cross-Browser + Visual Testing
print("[4/4] Running Visual & Cross-Browser Analysis...")
browser = BrowserTester(target_url)
dynamic_data = browser.run_dynamic_tests()

# Structured Logs
full_logs = {
    "static_analysis": static_data,
    "lighthouse_analysis": lighthouse_data,
    "load_testing": load_data,
    "cross_browser_testing": dynamic_data
}

print("Data collection complete. Sending to LLM...")

# AI Report Generation
final_report = generate_bug_report(
    str(full_logs),
    "page_screenshot.png"
)

# HTML Report Generation
generate_html_report(final_report)

# Console Output
print("\n" + "=" * 30)
print("FINAL AUTOMATED BUG REPORT")
print("=" * 30)

print(final_report)

print("\nHTML report generated successfully!")
print("Saved as: report.html")