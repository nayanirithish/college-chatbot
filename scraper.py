from bs4 import BeautifulSoup

from safe_requests import safe_get

import json

import os


# --------------------------------
# WEBSITE PAGES
# --------------------------------
pages = {

    "academic_calendar":
    (
        "https://www.vaagdevi.edu.in/"
        "academics/academic-calendar/"
    ),

    "exam_notifications":
    (
        "https://www.vaagdevi.edu.in/"
        "examination-fee-notification/"
    ),

    "holidays":
    (
        "https://www.vaagdevi.edu.in/"
        "holidays-list/"
    ),

    "placements":
    (
        "https://www.vaagdevi.edu.in/"
        "placement-details/"
    ),

    "admissions":
    (
        "https://www.vaagdevi.edu.in/"
        "admission-procedure/"
    ),

    "facilities":
    (
        "https://www.vaagdevi.edu.in/"
        "facilities/"
    ),

    "departments":
    (
        "https://www.vaagdevi.edu.in/"
    )
}


# --------------------------------
# CLEAN TEXT
# --------------------------------
def clean_text(text):

    return (

        text.replace("\n", " ")

        .replace("\t", " ")

        .replace("\r", " ")

        .replace("👉", "")

        .replace("–>", "")

        .replace("→", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# REMOVE DUPLICATES
# --------------------------------
def unique_list(items):

    unique = []

    seen = set()

    for item in items:

        key = item.lower()

        if key not in seen:

            seen.add(key)

            unique.append(item)

    return unique


# --------------------------------
# FINAL KNOWLEDGE
# --------------------------------
knowledge = {}


# --------------------------------
# SCRAPING LOOP
# --------------------------------
for category, url in pages.items():

    print(
        f"🔄 Scraping {category}..."
    )

    try:

        # --------------------------------
        # SAFE REQUEST
        # --------------------------------
        response = safe_get(url)

        if not response:

            knowledge[category] = {

                "keywords":
                (
                    category
                    .replace("_", " ")
                    .split()
                ),

                "response":
                (
                    "Unable to fetch data "
                    "currently."
                ),

                "related": []
            }

            continue

        # --------------------------------
        # PARSE HTML
        # --------------------------------
        soup = BeautifulSoup(

            response.text,

            "html.parser"
        )

        content = []

        # --------------------------------
        # MAIN CONTENT AREA
        # --------------------------------
        main_content = (

            soup.find(
                "div",
                class_="entry-content"
            )

            or

            soup.find(
                "div",
                class_="page-content"
            )

            or

            soup.find("article")

            or

            soup.body
        )

        # --------------------------------
        # EXTRACT CONTENT
        # --------------------------------
        elements = main_content.find_all([

            "h1",

            "h2",

            "h3",

            "p",

            "li"
        ])

        for item in elements:

            text = item.get_text(

                " ",

                strip=True
            )

            text = clean_text(
                text
            )

            # --------------------------------
            # FILTER SMALL TEXT
            # --------------------------------
            if len(text) < 30:

                continue

            # --------------------------------
            # FILTER USELESS TEXT
            # --------------------------------
            blocked = [

                "read more",

                "click here",

                "home",

                "admin",

                "copyright"
            ]

            if any(

                bad in text.lower()

                for bad in blocked
            ):

                continue

            content.append(text)

        # --------------------------------
        # REMOVE DUPLICATES
        # --------------------------------
        content = unique_list(
            content
        )

        # --------------------------------
        # LIMIT CONTENT
        # --------------------------------
        final_text = "\n\n".join(
            content[:8]
        )

        # --------------------------------
        # KEYWORDS
        # --------------------------------
        keywords = (

            category

            .replace("_", " ")

            .split()
        )

        # --------------------------------
        # EXTRA KEYWORDS
        # --------------------------------
        extra_keywords = {

            "academic_calendar": [

                "calendar",

                "academic calendar"
            ],

            "exam_notifications": [

                "exam",

                "results",

                "revaluation",

                "fee",

                "time table"
            ],

            "placements": [

                "placement",

                "jobs",

                "crt",

                "internship"
            ],

            "admissions": [

                "admission",

                "fee structure",

                "b category"
            ],

            "facilities": [

                "hostel",

                "library",

                "labs"
            ],

            "departments": [

                "cse",

                "ece",

                "eee",

                "civil",

                "mechanical"
            ]
        }

        if category in extra_keywords:

            keywords.extend(
                extra_keywords[category]
            )

        keywords = unique_list(
            keywords
        )

        # --------------------------------
        # SAVE KNOWLEDGE
        # --------------------------------
        knowledge[category] = {

            "keywords":
            keywords,

            "response":
            final_text,

            "related": []
        }

        print(
            f"✅ Completed {category}"
        )

    except Exception as e:

        print(
            f"❌ Error in {category}: {e}"
        )

        knowledge[category] = {

            "keywords":
            (
                category
                .replace("_", " ")
                .split()
            ),

            "response":
            (
                "Scraping error: "
                f"{str(e)}"
            ),

            "related": []
        }


# --------------------------------
# SAVE JSON
# --------------------------------
output_path = os.path.join(

    "chatbot",

    "data.json"
)

with open(

    output_path,

    "w",

    encoding="utf-8"
) as f:

    json.dump(

        knowledge,

        f,

        indent=2,

        ensure_ascii=False
    )

print(
    "\n✅ Clean targeted scraping completed!"
)

print(
    f"📁 Saved to: {output_path}"
)