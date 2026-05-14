from aliases import ALIASES

from direct_links import DIRECT_LINKS

from fuzzy_search import get_similarity


# --------------------------------
# SEARCH CATEGORIES
# --------------------------------
SEARCH_GROUPS = {

    "admissions": [

        "admission",

        "fee",

        "fees",

        "fee structure",

        "b category",

        "spot admission",

        "application",

        "courses"
    ],

    "placements": [

        "placement",

        "placements",

        "crt",

        "internship",

        "jobs"
    ],

    "facilities": [

        "facility",

        "facilities",

        "hostel",

        "library",

        "digital library",

        "labs"
    ],

    "academics": [

        "syllabus",

        "calendar",

        "holiday",

        "regulation",

        "academic"
    ],

    "exams": [

        "exam",

        "results",

        "revaluation",

        "timetable",

        "time table",

        "notifications",

        "fee notification"
    ],

    "support": [

        "contact",

        "help",

        "phone",

        "email",

        "support"
    ],

    "events": [

        "event",

        "events",

        "news",

        "workshop",

        "seminar"
    ]
}


# --------------------------------
# CLEAN TEXT
# --------------------------------
def clean_text(text):

    return (

        text.lower()

        .replace("-", " ")

        .replace("_", " ")

        .replace(",", "")

        .replace(".", "")

        .replace("?", "")

        .replace("!", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# DETECT CATEGORY
# --------------------------------
def detect_category(user_message):

    for category, keywords in (
        SEARCH_GROUPS.items()
    ):

        for keyword in keywords:

            if keyword in user_message:

                return category

    return None


# --------------------------------
# EXACT LINK SEARCH
# --------------------------------
def exact_search(user_message):

    for keyword, data in (
        DIRECT_LINKS.items()
    ):

        if keyword == user_message:

            return (

                f"{data[0]}:\n\n"
                f"{data[1]}"
            )

    return None


# --------------------------------
# FUZZY SEARCH
# --------------------------------
def fuzzy_search(user_message):

    detected_category = (
        detect_category(user_message)
    )

    best_score = 0

    best_result = None

    # --------------------------------
    # SEARCH LOOP
    # --------------------------------
    for keyword, data in (
        DIRECT_LINKS.items()
    ):

        title, link = data

        keyword_lower = clean_text(
            keyword
        )

        # --------------------------------
        # BASE SCORE
        # --------------------------------
        score = get_similarity(

            keyword_lower,

            user_message
        )

        # --------------------------------
        # CATEGORY BOOST
        # --------------------------------
        if detected_category:

            category_words = (
                SEARCH_GROUPS[
                    detected_category
                ]
            )

            for word in category_words:

                if word in keyword_lower:

                    score += 15

        # --------------------------------
        # EXACT WORD BOOST
        # --------------------------------
        for word in (
            user_message.split()
        ):

            if word in keyword_lower:

                score += 10

        # --------------------------------
        # TITLE BOOST
        # --------------------------------
        title_lower = clean_text(
            title
        )

        title_score = get_similarity(

            title_lower,

            user_message
        )

        if title_score > score:

            score = title_score

        # --------------------------------
        # SAVE BEST
        # --------------------------------
        if score > best_score:

            best_score = score

            best_result = (
                title,
                link
            )

    # --------------------------------
    # CONFIDENCE CHECK
    # --------------------------------
    if (

        best_score >= 75

        and

        best_result
    ):

        title, link = best_result

        return (

            f"{title}:\n\n"

            f"{link}"
        )

    return None


# --------------------------------
# MAIN SEARCH ENGINE
# --------------------------------
def smart_intent_search(user_message):

    # --------------------------------
    # CLEAN INPUT
    # --------------------------------
    user_message = clean_text(
        user_message
    )

    # --------------------------------
    # EMPTY CHECK
    # --------------------------------
    if not user_message:

        return None

    # --------------------------------
    # ALIAS NORMALIZATION
    # --------------------------------
    if user_message in ALIASES:

        user_message = (
            ALIASES[user_message]
        )

    # --------------------------------
    # EXACT SEARCH
    # --------------------------------
    exact_result = exact_search(
        user_message
    )

    if exact_result:

        return exact_result

    # --------------------------------
    # FUZZY SEARCH
    # --------------------------------
    fuzzy_result = fuzzy_search(
        user_message
    )

    if fuzzy_result:

        return fuzzy_result

    return None