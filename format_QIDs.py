
''' 
Example: nwr["wikidata"~"^(Q492318|Q761534|Q540672|Q49213)$"] should return SEC members Alabama, Georgia, Auburn and Texas 
when run in OverPass API.

    To test: 
        [out:json][timeout:60][bbox:24.0,-106.0,42.0,-75.0];
        nwr["wikidata"~"^(Q492318|Q761534|Q540672|Q49213)$"]["amenity"="university"]->.shortlist;

        .shortlist out center;
'''

def format_QIDs(qid_list):
    """
    Formats a list of Wikidata QIDs into a regex pattern for Overpass API queries.

    Parameters:
    - qid_list: list of str, each representing a Wikidata QID (e.g., ["Q492318", "Q761534"]).

    Returns:
    - str: A regex pattern string suitable for Overpass API queries.
    """
    # Join the QIDs with{wikidata} the regex OR operator and wrap them in parentheses
    regex_pattern = "|".join(qid_list)
    return f'nwr["wikidata"~"^({regex_pattern})$"]'

print(format_QIDs(["Q492318", "Q761534", "Q540672", "Q49213"]))