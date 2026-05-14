from rapidfuzz import fuzz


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

        .replace(":", "")

        .replace(";", "")

        .replace("(", "")

        .replace(")", "")

        .replace("👉", "")

        .replace("–>", "")

        .replace("→", "")

        .replace("  ", " ")

        .strip()
    )


# --------------------------------
# REMOVE WEAK WORDS
# --------------------------------
def remove_weak_words(text):

    weak_words = [

        "details",

        "detail",

        "info",

        "information",

        "page",

        "services",

        "latest",

        "open",

        "link",

        "form",

        "please",

        "show",

        "give",

        "tell",

        "about",

        "need",

        "want",

        "all",

        "can",

        "you",

        "me",

        "for",

        "the",

        "a",

        "an",

        "is",

        "to"
    ]

    words = [

        word

        for word in text.split()

        if word not in weak_words
    ]

    return " ".join(words)


# --------------------------------
# KEYWORD BOOST
# --------------------------------
def keyword_boost(a_words, b_words):

    important_keywords = [

        "fee",

        "fees",

        "placement",

        "placements",

        "hostel",

        "library",

        "calendar",

        "syllabus",

        "exam",

        "results",

        "revaluation",

        "timetable",

        "crt",

        "internship",

        "events",

        "admission",

        "facilities",

        "department"
    ]

    boost = 0

    for word in a_words:

        if (

            word in b_words

            and

            word in important_keywords
        ):

            boost += 15

    return boost


# --------------------------------
# MAIN SIMILARITY FUNCTION
# --------------------------------
def get_similarity(a, b):

    # --------------------------------
    # CLEAN
    # --------------------------------
    a = clean_text(a)

    b = clean_text(b)

    # --------------------------------
    # REMOVE WEAK WORDS
    # --------------------------------
    a_clean = remove_weak_words(a)

    b_clean = remove_weak_words(b)

    # --------------------------------
    # EMPTY SAFETY
    # --------------------------------
    if not a_clean or not b_clean:

        return 0

    # --------------------------------
    # WORD ARRAYS
    # --------------------------------
    a_words = a_clean.split()

    b_words = b_clean.split()

    # --------------------------------
    # FUZZY SCORES
    # --------------------------------
    token_score = fuzz.token_sort_ratio(

        a_clean,

        b_clean
    )

    partial_score = fuzz.partial_ratio(

        a_clean,

        b_clean
    )

    ratio_score = fuzz.ratio(

        a_clean,

        b_clean
    )

    set_score = fuzz.token_set_ratio(

        a_clean,

        b_clean
    )

    # --------------------------------
    # FINAL BASE SCORE
    # --------------------------------
    final_score = max(

        token_score,

        partial_score,

        ratio_score,

        set_score
    )

    # --------------------------------
    # WORD MATCH BOOST
    # --------------------------------
    matching_words = 0

    for word in a_words:

        if word in b_words:

            matching_words += 1

    final_score += matching_words * 8

    # --------------------------------
    # IMPORTANT KEYWORD BOOST
    # --------------------------------
    final_score += keyword_boost(

        a_words,

        b_words
    )

    # --------------------------------
    # EXACT CONTAINS BOOST
    # --------------------------------
    if a_clean in b_clean:

        final_score += 12

    if b_clean in a_clean:

        final_score += 12

    # --------------------------------
    # LIMIT SCORE
    # --------------------------------
    if final_score > 100:

        final_score = 100

    return int(final_score)