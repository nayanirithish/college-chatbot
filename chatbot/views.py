from .models import ChatHistory

from openai_helper import ask_openai

from smart_search import smart_search

from facility_scraper import get_facility_data

from department_scraper import get_department_data

from admission_scraper import get_admission_data

from academic_calendar_scraper import (
    get_academic_calendar_data
)

from exam_scraper import (
    get_exam_notifications
)

from placement_scraper import (
    get_placement_notifications
)

from event_scraper import get_event_data

from syllabus_scraper import (
    get_syllabus_link
)

from django.http import JsonResponse

from django.views.decorators.csrf import (
    csrf_exempt
)

from django.shortcuts import render

import json
import os


from .models import ChatHistory

from django.http import JsonResponse

from django.views.decorators.csrf import (
    csrf_exempt
)

from django.shortcuts import render

import json
import os


# --------------------------------
# SAVE CHAT
# --------------------------------

def save_chat(user_message, bot_reply):

    try:

        ChatHistory.objects.create(

            user_message=user_message,

            bot_reply=bot_reply
        )

    except Exception as e:

        print(
            f"Chat Save Error: {e}"
        )


from .models import ChatHistory

from django.http import JsonResponse

from django.views.decorators.csrf import (
    csrf_exempt
)

from django.shortcuts import render

import json
import os


# --------------------------------
# SAVE CHAT
# --------------------------------

def save_chat(user_message, bot_reply):

    try:

        ChatHistory.objects.create(

            user_message=user_message,

            bot_reply=bot_reply
        )

    except Exception as e:

        print(
            f"Chat Save Error: {e}"
        )


# --------------------------------
# HOME PAGE
# --------------------------------

def home(request):

    return render(
        request,
        "chatbot.html"
    )


# --------------------------------
# CHAT API
# --------------------------------

@csrf_exempt
def chat(request):

    # --------------------------------
    # METHOD VALIDATION
    # --------------------------------

    if request.method != "POST":

        return JsonResponse({

            "reply":
            "Invalid Request Method"
        })

    # --------------------------------
    # SAFE JSON PARSE
    # --------------------------------

    try:

        data = json.loads(
            request.body
        )

    except Exception:

        return JsonResponse({

            "reply":
            "⚠️ Invalid request."
        })

    # --------------------------------
    # USER MESSAGE
    # --------------------------------

    user_message = (

        data.get(
            "message",
            ""
        )

        .lower()

        .strip()
    )

    # --------------------------------
    # EMPTY MESSAGE
    # --------------------------------

    if not user_message:

        return JsonResponse({

            "reply":
            "⚠️ Please enter a message."
        })

    # --------------------------------
    # SESSION STEP
    # --------------------------------

    step = request.session.get(
        "step"
    )

    # =================================
    # IMPORTANT:
    # STATE FLOWS BEFORE SMART SEARCH
    # =================================

    # --------------------------------
    # CALENDAR YEAR SELECTION
    # --------------------------------

    if step == "choose_calendar_year":

        calendar_data = request.session.get(
            "calendar_data",
            {}
        )

        for year in (
            calendar_data.keys()
        ):

            if year.lower() == user_message:

                items = (
                    calendar_data[year]
                )

                request.session[
                    "step"
                ] = ""

                return JsonResponse({

                    "reply":
                    f"📅 {year} Calendars:",

                    "calendar_options":
                    items
                })

    # --------------------------------
    # BRANCH SELECTION
    # --------------------------------

    if step == "choose_branch":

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

        if user_message in branches:

            request.session[
                "branch"
            ] = user_message.upper()

            request.session[
                "step"
            ] = "choose_regulation"

            return JsonResponse({

                "reply":
                (
                    f"✅ "
                    f"{user_message.upper()} selected.\n\n"
                    f"📚 Choose regulation:"
                ),

                "options": [

                    "R13",

                    "R14",

                    "R15",

                    "R18",

                    "R20",

                    "R22",

                    "R25"
                ]
            })

    # --------------------------------
    # REGULATION SELECTION
    # --------------------------------

    if step == "choose_regulation":

        regulations = [

            "r13",

            "r14",

            "r15",

            "r18",

            "r20",

            "r22",

            "r25"
        ]

        if user_message in regulations:

            branch = request.session.get(
                "branch",
                ""
            )

            regulation = (
                user_message.upper()
            )

            request.session.flush()

            syllabus_link = (
                get_syllabus_link(
                    branch,
                    regulation
                )
            )

            if syllabus_link:

                return JsonResponse({

                    "reply":
                    (
                        f"📘 "
                        f"{branch} "
                        f"{regulation} "
                        f"Syllabus:\n\n"
                        f"{syllabus_link}"
                    )
                })

            return JsonResponse({

                "reply":
                (
                    f"❌ Could not find "
                    f"{branch} "
                    f"{regulation} syllabus."
                )
            })

    # --------------------------------
    # PLACEMENT MENU SELECTION
    # --------------------------------

    if step == "placement_menu":

        if (
            user_message
            == "year wise placements"
        ):

            placement_data = (
                get_placement_notifications()
            )

            request.session[
                "placement_data"
            ] = placement_data

            request.session[
                "step"
            ] = "placement_years"

            years = list(
                placement_data.keys()
            )

            return JsonResponse({

                "reply":
                "📊 Choose Placement Year:",

                "options":
                years
            })

        elif user_message == "placement blog":

            return JsonResponse({

                "reply":
                (
                    "💼 Placement Blog:\n\n"
                    "https://vaagdeviplacementsinfo.blogspot.com/"
                )
            })

        elif user_message == "crt":

            return JsonResponse({

                "reply":
                (
                    "📘 CRT Page:\n\n"
                    "https://www.vaagdevi.edu.in/crt/"
                )
            })

        elif user_message == "internships":

            return JsonResponse({

                "reply":
                (
                    "🚀 Internship Page:\n\n"
                    "https://www.vaagdevi.edu.in/"
                    "parents-prospective/"
                    "internships-summer-final/"
                )
            })

    # --------------------------------
    # PLACEMENT YEAR SELECTION
    # --------------------------------

    if step == "placement_years":

        placement_data = request.session.get(
            "placement_data",
            {}
        )

        for year, item in (
            placement_data.items()
        ):

            if year.lower() == user_message:

                request.session[
                    "step"
                ] = ""

                return JsonResponse({

                    "reply":
                    (
                        f"📊 {item['title']}\n\n"
                        f"{item['link']}"
                    )
                })

    # --------------------------------
    # ADMISSION SELECTION
    # --------------------------------

    if step == "admission_menu":

        admission_data = (
            get_admission_data()
        )

        for key, item in (
            admission_data.items()
        ):

            if (
                user_message
                == item["title"].lower()
            ):

                request.session[
                    "step"
                ] = ""

                return JsonResponse({

                    "reply":
                    (
                        f"🎓 {item['title']}\n\n"
                        f"{item['link']}"
                    )
                })

    # --------------------------------
    # FACILITY SELECTION
    # --------------------------------

    if step == "facility_menu":

        facility_data = (
            get_facility_data()
        )

        for key, item in (
            facility_data.items()
        ):

            if (
                user_message
                == item["title"].lower()
            ):

                request.session[
                    "step"
                ] = ""

                return JsonResponse({

                    "reply":
                    (
                        f"🏫 {item['title']}\n\n"
                        f"{item['link']}"
                    )
                })

    # --------------------------------
    # DEPARTMENT SELECTION
    # --------------------------------

    if step == "department_menu":

        department_data = (
            get_department_data()
        )

        for key, item in (
            department_data.items()
        ):

            if (
                user_message
                == item["title"].lower()
            ):

                request.session[
                    "step"
                ] = ""

                return JsonResponse({

                    "reply":
                    (
                        f"🏛️ {item['title']}\n\n"
                        f"{item['link']}"
                    )
                })

    # --------------------------------
    # EVENT SELECTION
    # --------------------------------

    if step == "event_menu":

        event_data = (
            get_event_data()
        )

        for key, item in (
            event_data.items()
        ):

            if (
                user_message
                == item["title"].lower()
            ):

                request.session[
                    "step"
                ] = ""

                return JsonResponse({

                    "reply":
                    (
                        f"📢 {item['title']}\n\n"
                        f"{item['link']}"
                    )
                })

    # --------------------------------
    # SMART SEARCH
    # --------------------------------

    try:

        smart_reply = smart_search(
            user_message
        )

        if smart_reply:

            return JsonResponse({

                "reply":
                smart_reply
            })

    except Exception as e:

        print(
            f"Smart Search Error: {e}"
        )

    # --------------------------------
    # SYLLABUS FLOW
    # --------------------------------

    if "syllabus" in user_message:

        request.session[
            "step"
        ] = "choose_branch"

        return JsonResponse({

            "reply":
            "📘 Choose your branch:",

            "options": [

                "CSE",

                "ECE",

                "CSD",

                "CSM",

                "EEE",

                "Mechanical",

                "Civil",

                "MBA"
            ]
        })

    # --------------------------------
    # ACADEMIC CALENDAR
    # --------------------------------

    if "academic calendar" in user_message:

        try:

            calendar_data = (
                get_academic_calendar_data()
            )

            if not calendar_data:

                return JsonResponse({

                    "reply":
                    (
                        "⚠️ Unable to fetch "
                        "academic calendar."
                    )
                })

            request.session[
                "calendar_data"
            ] = calendar_data

            request.session[
                "step"
            ] = "choose_calendar_year"

            years = list(
                calendar_data.keys()
            )

            return JsonResponse({

                "reply":
                "📅 Choose Academic Year:",

                "options":
                years
            })

        except Exception:

            return JsonResponse({

                "reply":
                (
                    "⚠️ Unable to fetch "
                    "academic calendar."
                )
            })

    # --------------------------------
    # EXAM SECTION
    # --------------------------------

    exam_keywords = [

        "exam",

        "results",

        "revaluation",

        "notification",

        "time table",

        "timetable",

        "fee"
    ]

    if any(
        word in user_message
        for word in exam_keywords
    ):

        notifications = (
            get_exam_notifications()
        )

        filtered = []

        for item in notifications:

            title = item[
                "title"
            ].lower()

            if "fee" in user_message:

                if "fee" in title:

                    filtered.append(item)

            elif "result" in user_message:

                if "result" in title:

                    filtered.append(item)

            elif "revaluation" in user_message:

                if (
                    "revaluation" in title
                    or
                    "rv" in title
                    or
                    "rc" in title
                ):

                    filtered.append(item)

            elif (
                "time table"
                in user_message
                or
                "timetable"
                in user_message
            ):

                if (
                    "time table" in title
                    or
                    "timetable" in title
                ):

                    filtered.append(item)

            else:

                filtered.append(item)

        filtered = filtered[:10]

        return JsonResponse({

            "reply":
            "📢 Latest Exam Updates:",

            "calendar_options":
            filtered
        })

    # --------------------------------
    # PLACEMENTS MENU
    # --------------------------------

    if user_message in [

        "placement",

        "placements"
    ]:

        request.session[
            "step"
        ] = "placement_menu"

        return JsonResponse({

            "reply":
            "💼 Placement Services:",

            "options": [

                "Year Wise Placements",

                "Placement Blog",

                "CRT",

                "Internships"
            ]
        })

    # --------------------------------
    # ADMISSIONS MENU
    # --------------------------------

    if user_message in [

        "admission",

        "admissions"
    ]:

        request.session[
            "step"
        ] = "admission_menu"

        admission_data = (
            get_admission_data()
        )

        options = []

        for item in (
            admission_data.values()
        ):

            options.append(
                item["title"]
            )

        return JsonResponse({

            "reply":
            "🎓 Admission Services:",

            "options":
            options
        })

    # --------------------------------
    # FACILITIES MENU
    # --------------------------------

    if user_message in [

        "facility",

        "facilities"
    ]:

        request.session[
            "step"
        ] = "facility_menu"

        facility_data = (
            get_facility_data()
        )

        options = []

        for item in (
            facility_data.values()
        ):

            options.append(
                item["title"]
            )

        return JsonResponse({

            "reply":
            "🏫 College Facilities:",

            "options":
            options
        })

    # --------------------------------
    # DEPARTMENTS MENU
    # --------------------------------

    if user_message in [

        "department",

        "departments"
    ]:

        request.session[
            "step"
        ] = "department_menu"

        department_data = (
            get_department_data()
        )

        options = []

        for item in (
            department_data.values()
        ):

            options.append(
                item["title"]
            )

        return JsonResponse({

            "reply":
            "🏛️ Choose Department:",

            "options":
            options
        })

    # --------------------------------
    # EVENTS MENU
    # --------------------------------

    if user_message in [

        "event",

        "events",

        "news"
    ]:

        request.session[
            "step"
        ] = "event_menu"

        event_data = (
            get_event_data()
        )

        options = []

        for item in (
            event_data.values()
        ):

            options.append(
                item["title"]
            )

        return JsonResponse({

            "reply":
            "📢 Latest Campus Events:",

            "options":
            options
        })

    # --------------------------------
    # LOCAL KNOWLEDGE
    # --------------------------------

    try:

        file_path = os.path.join(

            os.path.dirname(__file__),

            "data.json"
        )

        with open(
            file_path,
            encoding="utf-8"
        ) as f:

            knowledge = json.load(f)

        for key, item in (
            knowledge.items()
        ):

            for keyword in (
                item["keywords"]
            ):

                if keyword in user_message:

                    return JsonResponse({

                        "reply":
                        item["response"]
                    })

    except Exception as e:

        print(
            f"Knowledge Error: {e}"
        )

    # --------------------------------
    # OPENAI FALLBACK
    # --------------------------------

    try:

        openai_prompt = f"""
        You are Vaagdevi College Assistant.

        Help students regarding:
        - admissions
        - placements
        - exams
        - facilities
        - departments
        - academics

        Keep replies:
        - short
        - clear
        - student friendly

        User Question:
        {user_message}
        """

        ai_reply = ask_openai(
            openai_prompt
        )

        if not ai_reply:

            ai_reply = (
                "⚠️ AI service unavailable."
            )

        return JsonResponse({

            "reply":
            ai_reply
        })

    except Exception as e:

        print(
            f"OpenAI Error: {e}"
        )

        return JsonResponse({

            "reply":
            (
                "⚠️ AI service temporarily unavailable."
            )
        })