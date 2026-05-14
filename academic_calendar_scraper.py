from bs4 import BeautifulSoup

import re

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

        .replace("(", " ")

        .replace(")", " ")

        .replace("/", " ")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_academic_calendar_data():

    # --------------------------------
    # CACHE
    # --------------------------------
    cached = cache.get(
        "academic_calendar_data"
    )

    if cached:

        return cached

    url = (
        "https://www.vaagdevi.edu.in/"
        "academics/academic-calendar/"
    )

    response = safe_get(url)

    if not response:

        return {}

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    calendar_data = {}

    seen = set()

    year_pattern = re.compile(
        r"20\d{2}\s*-\s*20\d{2}"
    )

    # --------------------------------
    # BLOCKED WORDS
    # --------------------------------
    blocked_words = [

        "b category",

        "admission",

        "spot admission",

        "fee",

        "notification",

        "results",

        "revaluation",

        "exam",

        "time table",

        "timetable",

        "verification",

        "service rules",

        "purchase committee"
    ]

    # --------------------------------
    # EXTRACT PDF LINKS ONLY
    # --------------------------------
    for link in soup.find_all(
        "a",
        href=True
    ):

        title = link.get_text(
            " ",
            strip=True
        )

        href = link.get(
            "href",
            ""
        )

        if not title or not href:

            continue

        # --------------------------------
        # ONLY PDF FILES
        # --------------------------------
        if ".pdf" not in href.lower():

            continue

        title_clean = clean_text(
            title
        )

        href_clean = clean_text(
            href
        )

        # --------------------------------
        # MUST CONTAIN ACADEMIC CALENDAR
        # --------------------------------
        if (
            "academic calendar"
            not in title_clean
        ):

            continue

        # --------------------------------
        # BLOCK INVALID FILES
        # --------------------------------
        blocked = False

        for word in blocked_words:

            if (

                word in title_clean

                or

                word in href_clean
            ):

                blocked = True
                break

        if blocked:

            continue

        # --------------------------------
        # FIX RELATIVE URL
        # --------------------------------
        if href.startswith("/"):

            href = (
                "https://www.vaagdevi.edu.in"
                + href
            )

        # --------------------------------
        # REMOVE DUPLICATES
        # --------------------------------
        unique_key = (
            title_clean + href
        )

        if unique_key in seen:

            continue

        seen.add(unique_key)

        # --------------------------------
        # FIND YEAR
        # --------------------------------
        match = year_pattern.search(
            title
        )

        if not match:

            match = year_pattern.search(
                href
            )

        if match:

            year = (
                match.group()
                + " Year"
            )

        else:

            year = (
                "Other Calendars"
            )

        # --------------------------------
        # CREATE CATEGORY
        # --------------------------------
        if year not in calendar_data:

            calendar_data[year] = []

        # --------------------------------
        # SAVE
        # --------------------------------
        calendar_data[year].append({

            "title": title,

            "link": href
        })

    # --------------------------------
    # REMOVE EMPTY YEARS
    # --------------------------------
    cleaned = {}

    for year, items in (
        calendar_data.items()
    ):

        if items:

            cleaned[year] = items

    # --------------------------------
    # CACHE SAVE
    # --------------------------------
    cache.set(

        "academic_calendar_data",

        cleaned,

        timeout=1800
    )

    return cleaned