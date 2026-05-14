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
    ]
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
# SAFE GET
# --------------------------------
def safe_get(url):

    headers = {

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
            "*/*;q=0.8"
        ),

        "Accept-Language":
        "en-US,en;q=0.5"
    }

    try:

        response = session.get(

            url,

            headers=headers,

            timeout=10
        )

        response.raise_for_status()

        return response

    # --------------------------------
    # TIMEOUT
    # --------------------------------
    except requests.exceptions.Timeout:

        print(
            f"⚠️ Timeout Error: {url}"
        )

    # --------------------------------
    # CONNECTION
    # --------------------------------
    except requests.exceptions.ConnectionError:

        print(
            f"⚠️ Connection Error: {url}"
        )

    # --------------------------------
    # HTTP ERRORS
    # --------------------------------
    except requests.exceptions.HTTPError as e:

        print(
            f"⚠️ HTTP Error: "
            f"{e}"
        )

    # --------------------------------
    # GENERIC REQUEST ERROR
    # --------------------------------
    except requests.exceptions.RequestException as e:

        print(
            f"⚠️ Request Error: "
            f"{e}"
        )

    # --------------------------------
    # UNKNOWN ERROR
    # --------------------------------
    except Exception as e:

        print(
            f"⚠️ Unexpected Error: "
            f"{e}"
        )

    return None