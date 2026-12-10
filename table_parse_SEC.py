import csv
import urllib.parse
import requests
from bs4 import BeautifulSoup

url = "https://en.wikipedia.org/wiki/Southeastern_Conference"
section_id = "Current_members"
col_index = 0  # 0 = first column (Institution)
output_csv = "SEC_members.csv"

headers = {"User-Agent": "Mozilla/5.0 (compatible; QIDScraper/1.0)"}
response = requests.get(url, headers=headers)
response.raise_for_status()
soup = BeautifulSoup(response.text, "html.parser")

# 1. Locate the section and first table
section = soup.select_one(f'section[aria-labelledby="{section_id}"]')
if not section:
    raise ValueError(f"Section '{section_id}' not found.")

table = section.find("table")
if not table:
    raise ValueError(f"No table found inside section '{section_id}'.")

# 2. Collect article titles from the target column (skipping header rows)
rows_data = []
for row in table.find_all("tr"):
    if not row.find("td"):  # Skip header-only rows
        continue

    cells = row.find_all(["th", "td"])
    if len(cells) <= col_index:
        continue

    target_cell = cells[col_index]
    title = None

    # Check all links in the cell to skip non-article links (like files or footnotes)
    for link in target_cell.find_all("a", href=True):
        href = link["href"]
        if href.startswith("#") or ":" in href.split("/")[-1]:
            continue

        # Extract the final segment of the path regardless of prefix
        path = urllib.parse.urlparse(href).path
        raw_title = path.split("/")[-1]
        if raw_title:
            title = urllib.parse.unquote(raw_title).replace("_", " ")
            break

    rows_data.append({"name": target_cell.get_text(strip=True), "title": title})

# Debug check: see what titles were extracted before calling the API
titles = list({item["title"] for item in rows_data if item["title"]})
print(f"Extracted {len(titles)} titles:", titles[:3])

# 3. Resolve all page titles to Wikidata QIDs in one API batch
titles = list({item["title"] for item in rows_data if item["title"]})
qid_map = {}

if titles:
    api_url = "https://en.wikipedia.org" + "/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "prop": "pageprops",
        "ppprop": "wikibase_item",
        "redirects": 1,  # Follow Wikipedia redirects automatically
        "titles": "|".join(titles[:50]),  # MediaWiki allows up to 50 titles per request
    }
    api_res = requests.get(api_url, params=params, headers=headers).json()

    # Map normalized and redirected titles back to the original link title
    norm_map = {n["from"]: n["to"] for n in api_res.get("query", {}).get("normalized", [])}
    redir_map = {r["from"]: r["to"] for r in api_res.get("query", {}).get("redirects", [])}

    page_qids = {}
    for page in api_res.get("query", {}).get("pages", {}).values():
        qid = page.get("pageprops", {}).get("wikibase_item")
        if qid:
            page_qids[page["title"]] = qid

    for orig_title in titles:
        resolved = norm_map.get(orig_title, orig_title)
        resolved = redir_map.get(resolved, resolved)
        qid_map[orig_title] = page_qids.get(resolved)

# 4. Print the results
for item in rows_data:
    item["qid"] = qid_map.get(item["title"])
    print(f"{item['name']} -> {item['qid']}")

with open(output_csv, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "title", "qid"])
    writer.writeheader()
    writer.writerows(rows_data)

print(f"\nSaved {len(rows_data)} rows to {output_csv}")