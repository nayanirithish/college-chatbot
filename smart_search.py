from aliases import ALIASES

from direct_links import DIRECT_LINKS

from intent_router import MENU_INTENTS

from fuzzy_search import get_similarity

from universal_scraper import (
    get_universal_data
)

from syllabus_scraper import (
    get_syllabus_link
)

from exam_scraper import (
    get_exam_notifications
)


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
# MAIN SMART SEARCH
# --------------------------------
def smart_search(user_message):

    # --------------------------------
    # CLEAN INPUT
    # --------------------------------
    user_message = clean_text(
        user_message
    )

    # --------------------------------
    # HOLIDAY SHORTCUT
    # --------------------------------
    if (
        "holiday" in user_message
        or
        "holidays" in user_message
    ):

        return (
            "📅 Holiday List:\n\n"
            "https://www.vaagdevi.edu.in/holidays-list/"
        )

    # --------------------------------
    # CONTACT SHORTCUT
    # --------------------------------
    if (
        "contact" in user_message
        or
        "phone" in user_message
        or
        "email" in user_message
        or
        "help desk" in user_message
    ):

        return (
            "📞 Contact Us:\n\n"
            "https://www.vaagdevi.edu.in/contact-us/"
        )

    # --------------------------------
    # MENU INTENT DETECTION
    # --------------------------------
    for keyword in MENU_INTENTS:

        if keyword in user_message:

            return None

    # --------------------------------
    # ALIAS NORMALIZATION
    # --------------------------------
    if user_message in ALIASES:

        user_message = clean_text(
            ALIASES[user_message]
        )

    # --------------------------------
    # SYLLABUS SEARCH
    # --------------------------------
    branches = [

        "cse",

        "ece",

        "csd",

        "csm",

        "eee",

        "mechanical",

        "civil",

        "mba"
    ]

    regulations = [

        "r13",

        "r14",

        "r15",

        "r18",

        "r20",

        "r22",

        "r25"
    ]

    found_branch = None

    found_regulation = None

    for branch in branches:

        if branch in user_message:

            found_branch = (
                branch.upper()
            )

    for regulation in regulations:

        if regulation in user_message:

            found_regulation = (
                regulation.upper()
            )

    # --------------------------------
    # DIRECT SYLLABUS RESPONSE
    # --------------------------------
    if (

        "syllabus"
        in user_message

        and

        found_branch

        and

        found_regulation
    ):

        syllabus_link = (
            get_syllabus_link(

                found_branch,

                found_regulation
            )
        )

        if syllabus_link:

            return (

                f"📘 "

                f"{found_branch} "

                f"{found_regulation} "

                f"Syllabus:\n\n"

                f"{syllabus_link}"
            )

        return (

            "⚠️ Syllabus not found "
            "for selected branch/regulation."
        )

    # --------------------------------
    # EXACT DIRECT MATCH
    # --------------------------------
    if user_message in DIRECT_LINKS:

        title, link = (
            DIRECT_LINKS[
                user_message
            ]
        )

        return (
            f"{title}:\n\n{link}"
        )

    # --------------------------------
    # FUZZY DIRECT SEARCH
    # --------------------------------
    best_score = 0

    best_result = None

    for keyword, data in (
        DIRECT_LINKS.items()
    ):

        title, link = data

        score = get_similarity(

            clean_text(keyword),

            user_message
        )

        # EXTRA BOOST
        if keyword in user_message:

            score += 15

        # KEYWORD BOOST
        for word in (
            user_message.split()
        ):

            if word in keyword:

                score += 5

        if score > best_score:

            best_score = score

            best_result = (
                title,
                link
            )

    # --------------------------------
    # HIGH CONFIDENCE DIRECT MATCH
    # --------------------------------
    if (

        best_score >= 90

        and

        best_result
    ):

        title, link = best_result

        return (
            f"{title}:\n\n{link}"
        )

    # --------------------------------
    # EXAM SEARCH
    # --------------------------------
    if (

        (
            "exam" in user_message

            or

            "notification"
            in user_message

            or

            "results"
            in user_message

            or

            "fee"
            in user_message

            or

            "revaluation"
            in user_message
        )

        and

        "syllabus" not in user_message
    ):

        filter_type = None

        if "fee" in user_message:

            filter_type = "fee"

        elif "result" in user_message:

            filter_type = "results"

        elif "revaluation" in user_message:

            filter_type = "revaluation"

        notifications = (
            get_exam_notifications(
                filter_type
            )
        )

        # SAFE FALLBACK
        if not notifications:

            return (
                "⚠️ Unable to fetch "
                "exam notifications currently."
            )

        reply = (
            "📢 Latest Exam Notifications:\n\n"
        )

        for item in notifications[:10]:

            reply += (

                f"📄 {item['title']}\n\n"

                f"{item['link']}\n\n"
            )

        return reply

    # --------------------------------
    # UNIVERSAL SEARCH
    # --------------------------------
    universal_data = (
        get_universal_data()
    )

    best_score = 0

    best_result = None

    for key, item in (
        universal_data.items()
    ):

        score = get_similarity(

            clean_text(key),

            user_message
        )

        # EXTRA BOOST
        if key in user_message:

            score += 10

        if score > best_score:

            best_score = score

            best_result = item

    # --------------------------------
    # UNIVERSAL MATCH
    # --------------------------------
    if (

        best_score >= 93

        and

        best_result
    ):

        return (

            f"🔗 "

            f"{best_result['title']}\n\n"

            f"{best_result['link']}"
        )

    # --------------------------------
    # NO RESULT
    # --------------------------------
    return None