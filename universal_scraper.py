from bs4 import BeautifulSoup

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

        .replace("→", "")

        .replace("|", " ")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_universal_data():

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

    data = {}

    links = soup.find_all(
        "a",
        href=True
    )

    # --------------------------------
    # BLOCKED ITEMS
    # --------------------------------
    blocked_words = [

        "",

        "#",

        "click here",

        "read more",

        "home",

        "menu",

        "apply now",

        "login",

        "register",

        "view more",

        "more",

        "know more"
    ]

    seen = set()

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

            .replace("–>", "")

            .strip()
        )

        title_lower = clean_text(
            title
        )

        # --------------------------------
        # SKIP EMPTY / BLOCKED
        # --------------------------------
        if not title_lower:

            continue

        if any(

            blocked == title_lower

            for blocked in blocked_words
        ):

            continue

        # --------------------------------
        # SKIP VERY SMALL TEXT
        # --------------------------------
        if len(title_lower) < 3:

            continue

        # --------------------------------
        # SKIP DUPLICATES
        # --------------------------------
        if (
            title_lower
            in seen
        ):

            continue

        seen.add(title_lower)

        # --------------------------------
        # FIX RELATIVE URLS
        # --------------------------------
        if href.startswith("/"):

            href = (
                "https://www.vaagdevi.edu.in"
                + href
            )

        # --------------------------------
        # SKIP JAVASCRIPT LINKS
        # --------------------------------
        if (

            "javascript:"
            in href.lower()

            or

            href == "#"
        ):

            continue

        data[
            title_lower
        ] = {

            "title": title,

            "link": href
        }

    return data