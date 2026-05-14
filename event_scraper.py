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

        .replace("▶", "")

        .replace("👉", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_event_data():

    # --------------------------------
    # CACHE CHECK
    # --------------------------------
    cached_data = cache.get(
        "event_data"
    )

    if cached_data:

        return cached_data

    url = "https://www.vaagdevi.edu.in/"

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

    event_data = {}

    links = soup.find_all(
        "a",
        href=True
    )

    # --------------------------------
    # ALLOWED KEYWORDS
    # --------------------------------
    allowed_keywords = [

        "conference",

        "workshop",

        "seminar",

        "hackathon",

        "event",

        "events",

        "news",

        "fest",

        "symposium",

        "technical",

        "webinar",

        "competition",

        "innovation",

        "training",

        "awareness",

        "celebration"
    ]

    # --------------------------------
    # BLOCKED ITEMS
    # --------------------------------
    blocked_titles = [

        "events",

        "e news",

        "view all news",

        "latest events and news",

        "milestones achievements",

        "read more",

        "fee notification",

        "results",

        "exam",

        "admission",

        "hostel",

        "placements"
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

            .replace("▶", "")

            .replace("→", "")

            .replace("👉", "")

            .strip()
        )

        title_lower = clean_text(
            title
        )

        # --------------------------------
        # SKIP SHORT TITLES
        # --------------------------------
        if len(title_lower) < 5:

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

            for keyword in allowed_keywords
        ):

            seen_titles.add(
                title_lower
            )

            # --------------------------------
            # FIX RELATIVE LINKS
            # --------------------------------
            if href.startswith("/"):

                href = (
                    "https://www.vaagdevi.edu.in"
                    + href
                )

            event_data[
                title_lower
            ] = {

                "title": title,

                "link": href
            }

    # --------------------------------
    # FALLBACK EVENT
    # --------------------------------
    if not event_data:

        event_data["events"] = {

            "title":
            "Campus Events & News",

            "link":
            "https://www.vaagdevi.edu.in/"
        }

    # --------------------------------
    # CACHE SAVE
    # --------------------------------
    cache.set(

        "event_data",

        event_data,

        timeout=1800
    )

    return event_data