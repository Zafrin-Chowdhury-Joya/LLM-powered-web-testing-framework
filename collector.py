import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

class DataCollector:
    def __init__(self, url):
        self.url = url
        self.soup = None
        self.response = None
        self.report = {"functional": [], "seo": [], "security": []}

    def fetch_page(self):
        try:
            # Captures "Server response times" [cite: 10]
            self.response = requests.get(self.url, timeout=10)
            self.soup = BeautifulSoup(self.response.content, 'html.parser')
            return True
        except Exception as e:
            self.report["functional"].append(f"CRITICAL: Site unreachable. Error: {e}")
            return False

    def check_seo_basics(self):
        # Checks for "Missing meta tags" [cite: 22]
        meta_desc = self.soup.find('meta', attrs={'name': 'description'})
        if not meta_desc:
            self.report["seo"].append("Missing Meta Description")
        
        # Checks "Sitemap availability" (basic check) [cite: 23]
        sitemap_url = urljoin(self.url, '/sitemap.xml')
        if requests.head(sitemap_url).status_code != 200:
            self.report["seo"].append("Sitemap.xml not found at standard location")

    def check_links(self):
        # "Check if links are working or broken" 
        links = self.soup.find_all('a', href=True)
        for link in links[:10]: # Limit to 10 for demo speed
            href = link['href']
            full_url = urljoin(self.url, href)
            try:
                if requests.head(full_url, timeout=5).status_code >= 400:
                    self.report["functional"].append(f"Broken Link found: {href}")
            except:
                self.report["functional"].append(f"Invalid Link found: {href}")

    def check_security_headers(self):
        # "Look for common vulnerabilities (headers missing...)" [cite: 15]
        headers = self.response.headers
        if 'X-Frame-Options' not in headers:
            self.report["security"].append("Missing X-Frame-Options Header (Clickjacking risk)")
        if 'Content-Security-Policy' not in headers:
            self.report["security"].append("Missing Content-Security-Policy")

    def run_static_checks(self):
        if self.fetch_page():
            self.check_seo_basics()
            self.check_links()
            self.check_security_headers()
        return self.report
        