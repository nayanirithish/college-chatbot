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

        .replace("(", " ")

        .replace(")", " ")

        .replace("/", " ")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def get_syllabus_link(

    branch,

    regulation
):

    main_url = (
        "https://www.vaagdevi.edu.in/"
        "academics/academic-syllabus/"
    )

    # --------------------------------
    # SAFE REQUEST
    # --------------------------------
    response = safe_get(
        main_url
    )

    if not response:

        return None

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    links = soup.find_all("a")

    branch = clean_text(
        branch
    )

    regulation = clean_text(
        regulation
    )

    branch_page = None

    # --------------------------------
    # BRANCH KEYWORDS
    # --------------------------------
    branch_keywords = {

        "cse": [
            "computer science",
            "cse"
        ],

        "ece": [
            "electronics",
            "ece"
        ],

        "eee": [
            "electrical",
            "eee"
        ],

        "mechanical": [
            "mechanical"
        ],

        "civil": [
            "civil"
        ],

        "mba": [
            "mba"
        ],

        "csd": [
            "data science",
            "csd"
        ],

        "csm": [
            "ai and ml",
            "artificial intelligence",
            "machine learning",
            "csm"
        ]
    }

    keywords = branch_keywords.get(
        branch,
        [branch]
    )

    # --------------------------------
    # FIND BRANCH PAGE
    # --------------------------------
    for link in links:

        text = clean_text(

            link.get_text(
                " ",
                strip=True
            )
        )

        href = link.get("href")

        if not href:

            continue

        # --------------------------------
        # IMPORTANT FIX
        # --------------------------------
        # Ignore timetable links
        # --------------------------------
        if (

            "time table" in text

            or

            "timetable" in text
        ):

            continue

        # --------------------------------
        # ONLY SYLLABUS LINKS
        # --------------------------------
        if (
            "syllabus" not in text
            and
            "regulation" not in text
        ):

            continue

        matched = False

        for word in keywords:

            if word in text:

                matched = True
                break

        if matched:

            # --------------------------------
            # FIX RELATIVE URL
            # --------------------------------
            if href.startswith("/"):

                href = (
                    "https://www.vaagdevi.edu.in"
                    + href
                )

            branch_page = href

            break

    # --------------------------------
    # NO BRANCH FOUND
    # --------------------------------
    if not branch_page:

        return None

    # --------------------------------
    # OPEN BRANCH PAGE
    # --------------------------------
    response2 = safe_get(
        branch_page
    )

    if not response2:

        return branch_page

    soup2 = BeautifulSoup(
        response2.text,
        "html.parser"
    )

    links2 = soup2.find_all("a")

    regulation_links = []

    # --------------------------------
    # FIND REGULATION PDF
    # --------------------------------
    for link in links2:

        text = clean_text(

            link.get_text(
                " ",
                strip=True
            )
        )

        href = link.get("href")

        if not href:

            continue

        # --------------------------------
        # SKIP TIMETABLE LINKS
        # --------------------------------
        if (

            "time table" in text

            or

            "timetable" in text
        ):

            continue

        # --------------------------------
        # FIX RELATIVE URL
        # --------------------------------
        if href.startswith("/"):

            href = (
                "https://www.vaagdevi.edu.in"
                + href
            )

        href_lower = clean_text(
            href
        )

        # --------------------------------
        # STORE MATCHES
        # --------------------------------
        if (

            regulation in text

            or

            regulation in href_lower
        ):

            regulation_links.append(
                href
            )

    # --------------------------------
    # RETURN PDF LINK
    # --------------------------------
    for link in regulation_links:

        if ".pdf" in link.lower():

            return link

    # --------------------------------
    # RETURN FIRST MATCH
    # --------------------------------
    if regulation_links:

        return regulation_links[0]

    # --------------------------------
    # FALLBACK
    # --------------------------------
    return branch_page