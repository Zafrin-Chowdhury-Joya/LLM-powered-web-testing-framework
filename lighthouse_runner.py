import subprocess
import json
import os
import shutil

class LighthouseRunner:
    def __init__(self, url):
        self.url = url
        self.output_file = "lighthouse_report.json"

    def run(self):
        # Clean up previous report if it exists
        if os.path.exists(self.output_file):
            os.remove(self.output_file)

        print(f"   Running Lighthouse for {self.url}...")
        print("   (This may take up to 2 minutes for large sites)")

        # COMMAND EXPLANATION:
        # npx --yes: Automatically say "yes" if it asks to install Lighthouse
        # --chrome-flags: Headless mode (no window)
        # --verbose: Show us what is happening!
        command = [
            "npx", "--yes", "lighthouse", 
            self.url, 
            "--output", "json", 
            "--output-path", self.output_file,
            "--chrome-flags=--headless=new --disable-gpu --no-sandbox", 
            "--only-categories", "performance,accessibility,seo",
            "--verbose" 
        ]

        try:
            # We removed 'stdout=subprocess.DEVNULL' so you can see the logs in your terminal
            # timeout=180 ensures it doesn't freeze forever (kills it after 3 mins)
            subprocess.run(command, check=True, timeout=180)
            
            return self._parse_report()
            
        except subprocess.TimeoutExpired:
            print("❌ Error: Lighthouse timed out (took longer than 3 minutes).")
            return {"error": "Lighthouse timed out."}
        except subprocess.CalledProcessError as e:
            print(f"❌ Lighthouse failed with code: {e.returncode}")
            return {"error": "Lighthouse failed to run. Check the logs above."}
        except Exception as e:
            print(f"❌ Python Error: {e}")
            return {"error": f"Failed to run Lighthouse: {str(e)}"}

    def _parse_report(self):
        if not os.path.exists(self.output_file):
            return {"error": "Lighthouse report file not generated."}

        try:
            with open(self.output_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Extract Core Web Vitals 
            audits = data.get("audits", {})
            categories = data.get("categories", {})

            metrics = {
                "Performance Score": int(categories.get("performance", {}).get("score", 0) * 100),
                "Accessibility Score": int(categories.get("accessibility", {}).get("score", 0) * 100),
                "SEO Score": int(categories.get("seo", {}).get("score", 0) * 100),
                "LCP (Largest Contentful Paint)": audits.get("largest-contentful-paint", {}).get("displayValue"),
                "CLS (Cumulative Layout Shift)": audits.get("cumulative-layout-shift", {}).get("displayValue"),
                "TBT (Total Blocking Time)": audits.get("total-blocking-time", {}).get("displayValue"),
                "Speed Index": audits.get("speed-index", {}).get("displayValue"),
            }
            
            # Clean up the JSON file
            os.remove(self.output_file)
            return {"lighthouse_metrics": metrics}
            
        except Exception as e:
            return {"error": f"Failed to parse report: {str(e)}"}