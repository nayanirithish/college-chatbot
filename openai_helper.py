from dotenv import load_dotenv

from openai import OpenAI

import os


# --------------------------------
# LOAD ENV
# --------------------------------
load_dotenv()


# --------------------------------
# API KEY
# --------------------------------
api_key = os.getenv(
    "OPENAI_API_KEY"
)


# --------------------------------
# CLIENT
# --------------------------------
client = None

if api_key:

    try:

        client = OpenAI(
            api_key=api_key
        )

    except Exception:

        client = None


# --------------------------------
# CLEAN RESPONSE
# --------------------------------
def clean_reply(reply):

    if not reply:

        return (
            "⚠️ No response generated."
        )

    return (

        reply

        .replace("*", "")

        .replace("#", "")

        .strip()
    )


# --------------------------------
# MAIN FUNCTION
# --------------------------------
def ask_openai(prompt):

    # --------------------------------
    # API KEY CHECK
    # --------------------------------
    if not api_key:

        return (
            "⚠️ AI assistant is "
            "currently unavailable."
        )

    # --------------------------------
    # CLIENT CHECK
    # --------------------------------
    if not client:

        return (
            "⚠️ OpenAI client "
            "could not initialize."
        )

    try:

        response = (
            client.chat.completions.create(

                model="gpt-4o-mini",

                messages=[

                    {
                        "role": "system",

                        "content":
                        (
                            "You are Vaagdevi "
                            "College Assistant. "

                            "Help students with "
                            "college related queries. "

                            "Keep replies:\n"
                            "- short\n"
                            "- clear\n"
                            "- student friendly\n"
                            "- professional\n"

                            "Do not generate "
                            "very lengthy responses."
                        )
                    },

                    {
                        "role": "user",

                        "content": prompt
                    }
                ],

                temperature=0.5,

                max_tokens=250
            )
        )

        reply = (

            response

            .choices[0]

            .message.content
        )

        return clean_reply(reply)

    # --------------------------------
    # API ERRORS
    # --------------------------------
    except Exception as e:

        error_text = str(e).lower()

        print(
            f"OpenAI Error: {e}"
        )

        # --------------------------------
        # QUOTA ERROR
        # --------------------------------
        if (

            "quota" in error_text

            or

            "insufficient_quota"
            in error_text
        ):

            return (
                "⚠️ AI service quota "
                "exceeded currently."
            )

        # --------------------------------
        # INVALID API KEY
        # --------------------------------
        if (

            "api key" in error_text

            or

            "authentication"
            in error_text

            or

            "invalid_api_key"
            in error_text
        ):

            return (
                "⚠️ Invalid OpenAI "
                "API key."
            )

        # --------------------------------
        # RATE LIMIT
        # --------------------------------
        if (

            "rate limit" in error_text

            or

            "too many requests"
            in error_text
        ):

            return (
                "⚠️ AI service is "
                "busy currently. "
                "Please try again."
            )

        # --------------------------------
        # CONNECTION ERROR
        # --------------------------------
        if (

            "connection" in error_text

            or

            "timeout" in error_text
        ):

            return (
                "⚠️ Unable to connect "
                "to AI service."
            )

        # --------------------------------
        # GENERIC ERROR
        # --------------------------------
        return (
            "⚠️ AI service is "
            "temporarily unavailable."
        )