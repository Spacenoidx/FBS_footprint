import urllib.parse
import requests

def get_page_props(url: str, prop_filter: str = None, user_agent: str = "WikiPropsClient/1.0") -> dict:
    """
    Fetches MediaWiki pageprops for a given Wikipedia/Wikimedia URL.
    
    Args:
        url: Full URL to the wiki page (e.g., 'https://wikipedia.org').
        prop_filter: Optional specific property to fetch (e.g., 'wikibase_item'). 
                     If None, returns all available pageprops.
        user_agent: Custom User-Agent header (required by Wikimedia API policy).
        
    Returns:
        A dictionary of page properties (e.g., {'wikibase_item': 'Q183297', ...}).
    """
    parsed = urllib.parse.urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError(f"Invalid URL provided: {url}")

    # Extract title from standard /wiki/Title paths
    if "/wiki/" in parsed.path:
        raw_title = parsed.path.split("/wiki/", 1)[1]
    else:
        raise ValueError("URL must contain '/wiki/' to extract the page title.")

    # Decode URL-encoded characters (e.g., %27 -> ') and replace underscores
    title = urllib.parse.unquote(raw_title).replace("_", " ")

    # Dynamically build the API endpoint for whatever language/project URL was passed
    api_url = f"{parsed.scheme}://{parsed.netloc}/w/api.php"

    params = {
        "action": "query",
        "format": "json",
        "formatversion": "2",  # Cleaner JSON structure (lists instead of page_id dicts)
        "titles": title,
        "prop": "pageprops",
        "redirects": 1,        # Automatically follow page redirects
    }

    if prop_filter:
        params["ppprop"] = prop_filter

    headers = {"User-Agent": user_agent}
    response = requests.get(api_url, params=params, headers=headers, timeout=10)
    response.raise_for_status()
    data = response.json()

    pages = data.get("query", {}).get("pages", [])
    if not pages or pages[0].get("missing"):
        return {}

    return pages[0].get("pageprops", {})


def get_qid(url: str, user_agent: str = "WikiPropsClient/1.0") -> str | None:
    """Convenience helper to return just the Wikidata QID for a URL."""
    props = get_page_props(url, prop_filter="wikibase_item", user_agent=user_agent)
    return props.get("wikibase_item")
