import io
import os
import pypdf
import requests
from playwright.sync_api import sync_playwright

class NamedLink:
    name: str
    link: str

    def __init__(self, pair: dict):
        self.name = pair.get("name", "")
        self.link = pair.get("link", "")

class ENZLinks:
    local_links: list[NamedLink]
    regional_links: list[NamedLink]

    def __init__(self, script_output: dict):
        self.local_links = [NamedLink(link) for link in script_output.get("local_links", [])]
        self.regional_links = [NamedLink(link) for link in script_output.get("regional_links", [])]

class Electionz:
    page_url: str = "https://www.electionz.com/LGE2025_resource/results.html"
    js_code: str

    def __init__(self):
        script_path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "js", "electionz.js"))
        with open(script_path, "r", encoding="utf-8") as f:
            self.js_code = f.read()

    def get_links(self) -> ENZLinks:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            page.goto(self.page_url)
            page.wait_for_load_state("networkidle")
            script_output = page.evaluate(self.js_code)

            return ENZLinks(script_output)

    def get_pdf_text(self, pdf_url: str) -> str:

        response = requests.get(pdf_url)
        response.raise_for_status()

        pdf_data = response.content
        pdf_reader = pypdf.PdfReader(io.BytesIO(pdf_data))

        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"

        return text