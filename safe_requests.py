import requests

from requests.adapters import HTTPAdapter

from urllib3.util.retry import Retry


# --------------------------------
# SESSION
# --------------------------------
session = requests.Session()


# --------------------------------
# RETRY STRATEGY
# --------------------------------
retry_strategy = Retry(

    total=3,

    connect=3,

    read=3,

    backoff_factor=1,

    status_forcelist=[

        429,

        500,

        502,

        503,

        504
    ],

    allowed_methods=[

        "GET"
    ],

    raise_on_status=False
)


# --------------------------------
# ADAPTER
# --------------------------------
adapter = HTTPAdapter(

    max_retries=retry_strategy
)

session.mount(
    "http://",
    adapter
)

session.mount(
    "https://",
    adapter
)


# --------------------------------
# DEFAULT HEADERS
# --------------------------------
HEADERS = {

    "User-Agent":
    (
        "Mozilla/5.0 "
        "(Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 "
        "(KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),

    "Accept":
    (
        "text/html,"
        "application/xhtml+xml,"
        "application/xml;q=0.9,"
        "image/avif,"
        "image/webp,"
        "*/*;q=0.8"
    ),

    "Accept-Language":
    "en-US,en;q=0.9",

    "Connection":
    "keep-alive"
}


# --------------------------------
# SAFE GET
# --------------------------------
def safe_get(

    url,

    timeout=10
):

    try:

        response = session.get(

            url,

            headers=HEADERS,

            timeout=timeout
        )

        # --------------------------------
        # STATUS CHECK
        # --------------------------------
        response.raise_for_status()

        return response

    # --------------------------------
    # TIMEOUT
    # --------------------------------
    except requests.exceptions.Timeout:

        print(

            f"⚠️ Timeout Error:\n"

            f"{url}"
        )

    # --------------------------------
    # CONNECTION ERROR
    # --------------------------------
    except requests.exceptions.ConnectionError:

        print(

            f"⚠️ Connection Error:\n"

            f"{url}"
        )

    # --------------------------------
    # HTTP ERROR
    # --------------------------------
    except requests.exceptions.HTTPError as e:

        print(

            f"⚠️ HTTP Error:\n"

            f"{e}"
        )

    # --------------------------------
    # REQUEST ERROR
    # --------------------------------
    except requests.exceptions.RequestException as e:

        print(

            f"⚠️ Request Error:\n"

            f"{e}"
        )

    # --------------------------------
    # UNKNOWN ERROR
    # --------------------------------
    except Exception as e:

        print(

            f"⚠️ Unexpected Error:\n"

            f"{e}"
        )

    return None


# --------------------------------
# QUICK TEST
# --------------------------------
if __name__ == "__main__":

    test_url = (
        "https://www.vaagdevi.edu.in/"
    )

    response = safe_get(
        test_url
    )

    if response:

        print(
            "✅ Connection Successful"
        )

        print(
            f"Status Code: "
            f"{response.status_code}"
        )

    else:

        print(
            "❌ Request Failed"
        )