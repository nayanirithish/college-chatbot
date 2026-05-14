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

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_admission_data():

    # --------------------------------
    # CACHE CHECK
    # --------------------------------
    cached_data = cache.get(
        "admission_data"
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

    admission_data = {}

    links = soup.find_all(
        "a",
        href=True
    )

    # --------------------------------
    # KEYWORDS
    # --------------------------------
    keywords = [

        "admission procedure",

        "courses offered",

        "fee structure",

        "b category",

        "spot admissions",

        "application form",

        "admissions"
    ]

    # --------------------------------
    # BLOCKED DUPLICATES
    # --------------------------------
    blocked_titles = [

        "application form for spot admissions",

        "b category application form"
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
        # MATCH KEYWORDS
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

            admission_data[
                title_lower
            ] = {

                "title": title,

                "link": href
            }

    # --------------------------------
    # MANUAL FALLBACKS
    # --------------------------------
    if "fee structure" not in admission_data:

        admission_data[
            "fee structure"
        ] = {

            "title":
            "Courses Offered & Fee Structure",

            "link":
            "https://www.vaagdevi.edu.in/courses-offered-3/"
        }

    if "courses offered" not in admission_data:

        admission_data[
            "courses offered"
        ] = {

            "title":
            "Courses Offered",

            "link":
            "https://www.vaagdevi.edu.in/courses-offered-3/"
        }

    # --------------------------------
    # CACHE SAVE
    # --------------------------------
    cache.set(

        "admission_data",

        admission_data,

        timeout=1800
    )

    return admission_data