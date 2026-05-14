from bs4 import BeautifulSoup

from django.core.cache import cache

from safe_requests import safe_get


# --------------------------------
# CLEAN TEXT
# --------------------------------
def clean_text(text):

    return (

        text.lower()

        .replace("&", "and")

        .replace("-", " ")

        .replace("_", " ")

        .replace(",", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_department_data():

    # --------------------------------
    # CACHE CHECK
    # --------------------------------
    cached_data = cache.get(
        "department_data"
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

    department_data = {}

    links = soup.find_all(
        "a",
        href=True
    )

    # --------------------------------
    # KEYWORDS
    # --------------------------------
    keywords = [

        "cse",

        "computer science",

        "artificial intelligence",

        "ai and ml",

        "data science",

        "csm",

        "csd",

        "ece",

        "eee",

        "mechanical",

        "civil",

        "mba",

        "bsh"
    ]

    # --------------------------------
    # BLOCKED WORDS
    # --------------------------------
    blocked_words = [

        "fee",

        "notification",

        "exam",

        "results",

        "placements",

        "hostel"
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
        # REMOVE DUPLICATES
        # --------------------------------
        if (
            title_lower
            in seen_titles
        ):

            continue

        # --------------------------------
        # SKIP BLOCKED CONTENT
        # --------------------------------
        if any(

            blocked in title_lower

            for blocked in blocked_words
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

            department_data[
                title_lower
            ] = {

                "title": title,

                "link": href
            }

    # --------------------------------
    # MANUAL FALLBACKS
    # --------------------------------
    manual_departments = {

        "cse": {

            "title":
            "Computer Science Engineering",

            "link":
            "https://www.vaagdevi.edu.in/department-of-cse/"
        },

        "csm": {

            "title":
            "Computer Science and Machine Learning",

            "link":
            "https://www.vaagdevi.edu.in/csm/"
        },

        "csd": {

            "title":
            "Computer Science and Data Science",

            "link":
            "https://www.vaagdevi.edu.in/csd/"
        },

        "ece": {

            "title":
            "Electronics and Communication Engineering",

            "link":
            "https://www.vaagdevi.edu.in/department-of-ece/"
        },

        "eee": {

            "title":
            "Electrical and Electronics Engineering",

            "link":
            "https://www.vaagdevi.edu.in/department-of-eee/"
        },

        "mechanical": {

            "title":
            "Mechanical Engineering",

            "link":
            "https://www.vaagdevi.edu.in/department-of-me/"
        },

        "civil": {

            "title":
            "Civil Engineering",

            "link":
            "https://www.vaagdevi.edu.in/department-of-ce/"
        },

        "mba": {

            "title":
            "MBA Department",

            "link":
            "https://www.vaagdevi.edu.in/department-of-mba/"
        }
    }

    for key, value in (
        manual_departments.items()
    ):

        if key not in department_data:

            department_data[key] = value

    # --------------------------------
    # CACHE SAVE
    # --------------------------------
    cache.set(

        "department_data",

        department_data,

        timeout=1800
    )

    return department_data