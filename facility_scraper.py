from bs4 import BeautifulSoup

from django.core.cache import cache

from safe_requests import safe_get


# --------------------------------
# CLEAN TEXT
# --------------------------------
def clean_text(text):

    return (

        text.lower()

        .replace("-", " ")

        .replace("_", " ")

        .replace(",", "")

        .replace("👉", "")

        .replace("–>", "")

        .replace("→", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_facility_data():

    # --------------------------------
    # CACHE CHECK
    # --------------------------------
    cached_data = cache.get(
        "facility_data"
    )

    if cached_data:

        return cached_data

    url = (
        "https://www.vaagdevi.edu.in/"
        "facilities/"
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

    facility_data = {}

    links = soup.find_all(
        "a",
        href=True
    )

    # --------------------------------
    # KEYWORDS
    # --------------------------------
    keywords = [

        "hostel",

        "hostels",

        "institutional facilities",

        "physical facilities",

        "academic facilities",

        "library",

        "digital library",

        "sports",

        "transport",

        "canteen",

        "facilities"
    ]

    # --------------------------------
    # BLOCKED ITEMS
    # --------------------------------
    blocked_titles = [

        "facilities",

        "read more",

        "click here",

        "results",

        "exam",

        "notification",

        "placements",

        "events"
    ]

    seen_titles = set()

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

        # --------------------------------
        # CLEAN TITLE
        # --------------------------------
        title = (

            title

            .replace("–>", "")

            .replace("→", "")

            .replace("👉", "")

            .strip()
        )

        title_lower = clean_text(
            title
        )

        # --------------------------------
        # SKIP SHORT TEXT
        # --------------------------------
        if len(title_lower) < 4:

            continue

        # --------------------------------
        # SKIP DUPLICATES
        # --------------------------------
        if (
            title_lower
            in seen_titles
        ):

            continue

        # --------------------------------
        # SKIP BLOCKED
        # --------------------------------
        if any(

            blocked in title_lower

            for blocked in blocked_titles
        ):

            continue

        # --------------------------------
        # KEYWORD MATCH
        # --------------------------------
        if any(

            keyword in title_lower

            for keyword in keywords
        ):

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

            facility_data[
                title_lower
            ] = {

                "title": title,

                "link": href
            }

    # --------------------------------
    # MANUAL FALLBACKS
    # --------------------------------
    manual_facilities = {

        "academic facilities": {

            "title":
            "Academic Facilities",

            "link":
            "https://www.vaagdevi.edu.in/academic-facilities/"
        },

        "physical facilities": {

            "title":
            "Physical Facilities",

            "link":
            "https://www.vaagdevi.edu.in/physical-facilities/"
        },

        "hostel": {

            "title":
            "Hostel Facilities",

            "link":
            "https://www.vaagdevi.edu.in/hostels/"
        },

        "library": {

            "title":
            "Library",

            "link":
            "https://www.vaagdevi.edu.in/library/"
        },

        "digital library": {

            "title":
            "Digital Library",

            "link":
            "https://www.vaagdevi.edu.in/digital-library/"
        }
    }

    for key, value in (
        manual_facilities.items()
    ):

        if key not in facility_data:

            facility_data[key] = value

    # --------------------------------
    # CACHE SAVE
    # --------------------------------
    cache.set(

        "facility_data",

        facility_data,

        timeout=1800
    )

    return facility_data