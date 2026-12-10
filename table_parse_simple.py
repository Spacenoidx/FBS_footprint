import requests
from bs4 import BeautifulSoup

url = "https://en.wikipedia.org/wiki/Atlantic_Coast_Conference"
section_id = "Full_members"

headers = {"User-Agent": "Mozilla/5.0 (compatible; SimpleScraper/1.0)"}
response = requests.get(url, headers=headers)
response.raise_for_status()
soup = BeautifulSoup(response.text, "html.parser")

# 1. Select the <section> by its aria-labelledby attribute
section = soup.select_one(f'section[aria-labelledby="{section_id}"]')
if not section:
    raise ValueError(f"Section '{section_id}' not found.")

# 2. Find the first <table> strictly inside that <section>
table = section.find("table")
if not table:
    raise ValueError(f"No table found inside section '{section_id}'.")

# 3. Extract and print each row
for row in table.find_all("tr")[1:]:
    cells = [cell.get_text(strip=True) for cell in row.find_all(["th", "td"])]
    if cells:
        print(cells)