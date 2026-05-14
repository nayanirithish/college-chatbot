from bs4 import BeautifulSoup

from django.core.cache import cache

from safe_requests import safe_get


# --------------------------------
# CLEAN TEXT
# --------------------------------
def clean_text(text):

    return (

        text.lower()

        .replace("👉", "")

        .replace("–>", "")

        .replace("→", "")

        .replace("-", " ")

        .replace("_", " ")

        .replace(",", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_exam_notifications(
    filter_type=None
):

    # --------------------------------
    # CACHE KEY
    # --------------------------------
    cache_key = (
        f"exam_notifications_"
        f"{filter_type}"
    )

    cached_data = cache.get(
        cache_key
    )

    if cached_data:

        return cached_data

    url = (
        "https://www.vaagdevi.edu.in/"
        "examination-fee-notification/"
    )

    # --------------------------------
    # SAFE REQUEST
    # --------------------------------
    response = safe_get(url)

    if not response:

        return []

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    notifications = []

    links = soup.find_all(
        "a",
        href=True
    )

    # --------------------------------
    # LOOP LINKS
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
        # SKIP SMALL / JUNK
        # --------------------------------
        if len(title_lower) < 5:

            continue

        blocked_words = [

            "read more",

            "click here",

            "home",

            "contact",

            "about us",

            "courses offered",

            "service rules",

            "purchase committee",

            "feedback system"
        ]

        if any(

            word in title_lower

            for word in blocked_words
        ):

            continue

        # --------------------------------
        # FILTER TYPES
        # --------------------------------
        if filter_type == "fee":

            if (
                "fee"
                not in title_lower
            ):

                continue

        elif filter_type == "results":

            if (
                "result"
                not in title_lower
            ):

                continue

        elif filter_type == "timetable":

            if (

                "time table"
                not in title_lower

                and

                "timetable"
                not in title_lower
            ):

                continue

        elif filter_type == "revaluation":

            if (

                "revaluation"
                not in title_lower

                and

                "rc rv"
                not in title_lower

                and

                "rv"
                not in title_lower
            ):

                continue

        else:

            keywords = [

                "notification",

                "exam",

                "time table",

                "results",

                "revaluation",

                "fee",

                "mid",

                "schedule",

                "circular"
            ]

            if not any(

                word in title_lower

                for word in keywords
            ):

                continue

        # --------------------------------
        # FIX RELATIVE LINKS
        # --------------------------------
        if href.startswith("/"):

            href = (
                "https://www.vaagdevi.edu.in"
                + href
            )

        notifications.append({

            "title": title,

            "link": href
        })

    # --------------------------------
    # REMOVE DUPLICATES
    # --------------------------------
    unique = []

    seen = set()

    for item in notifications:

        clean_title = clean_text(
            item["title"]
        )

        if clean_title not in seen:

            seen.add(clean_title)

            unique.append(item)

    # --------------------------------
    # LIMIT RESULTS
    # --------------------------------
    final_data = unique[:25]

    # --------------------------------
    # CACHE SAVE
    # --------------------------------
    cache.set(

        cache_key,

        final_data,

        timeout=1800
    )

    return final_data