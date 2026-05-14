from bs4 import BeautifulSoup

from safe_requests import safe_get

import re


# --------------------------------
# CLEAN TEXT
# --------------------------------
def clean_text(text):

    return (

        text.lower()

        .replace("–", "-")

        .replace("_", " ")

        .replace(",", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# EXTRACT YEAR
# --------------------------------
def extract_year(title):

    match = re.search(

        r"(20\d{2}\s*-\s*20\d{2})",

        title
    )

    if match:

        return match.group(1)

    return None


# --------------------------------
# PLACEMENT DATA
# --------------------------------
def get_placement_notifications():

    url = (
        "https://www.vaagdevi.edu.in/"
        "placement-details/"
    )

    # --------------------------------
    # SAFE REQUEST
    # --------------------------------
    response = safe_get(url)

    if not response:

        return {}

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    placements = {}

    links = soup.find_all(
        "a",
        href=True
    )

    seen_titles = set()

    # --------------------------------
    # KEYWORDS
    # --------------------------------
    keywords = [

        "placements in",

        "placement details",

        "placement statistics",

        "placement record"
    ]

    # --------------------------------
    # LINK EXTRACTION
    # --------------------------------
    for link in links:

        title = link.get_text(
            " ",
            strip=True
        )

        href = link.get("href")

        if not title or not href:

            continue

        title = (

            title

            .replace("👉", "")

            .replace("–>", "")

            .replace("→", "")

            .strip()
        )

        title_lower = clean_text(
            title
        )

        # --------------------------------
        # KEYWORD CHECK
        # --------------------------------
        if not any(

            keyword in title_lower

            for keyword in keywords
        ):

            continue

        # --------------------------------
        # REMOVE DUPLICATES
        # --------------------------------
        if title_lower in seen_titles:

            continue

        seen_titles.add(
            title_lower
        )

        # --------------------------------
        # FIX RELATIVE URL
        # --------------------------------
        if href.startswith("/"):

            href = (
                "https://www.vaagdevi.edu.in"
                + href
            )

        # --------------------------------
        # EXTRACT YEAR
        # --------------------------------
        year = extract_year(
            title
        )

        # --------------------------------
        # FALLBACK TITLE
        # --------------------------------
        if not year:

            year = title

        placements[year] = {

            "title": title,

            "link": href
        }

    # --------------------------------
    # MANUAL FALLBACK
    # --------------------------------
    if not placements:

        placements["placement details"] = {

            "title":
            "Placement Details",

            "link":
            (
                "https://www.vaagdevi.edu.in/"
                "placement-details/"
            )
        }

    return placements


# --------------------------------
# PLACEMENT BLOG
# --------------------------------
def get_placement_blog():

    return {

        "title":
        "Placement Blog",

        "link":
        (
            "https://"
            "vaagdeviplacementsinfo.blogspot.com/"
        )
    }


# --------------------------------
# CRT PAGE
# --------------------------------
def get_crt_page():

    return {

        "title":
        "CRT Page",

        "link":
        "https://www.vaagdevi.edu.in/crt/"
    }


# --------------------------------
# INTERNSHIP PAGE
# --------------------------------
def get_internship_page():

    return {

        "title":
        "Internship Page",

        "link":
        (
            "https://www.vaagdevi.edu.in/"
            "parents-prospective/"
            "internships-summer-final/"
        )
    }


# --------------------------------
# PLACEMENT GALLERY
# --------------------------------
def get_placement_gallery():

    return {

        "title":
        "Placement Gallery",

        "link":
        (
            "https://www.vaagdevi.edu.in/"
            "placement-gallery/"
        )
    }