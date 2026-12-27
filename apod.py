import re
from datetime import date
from html import unescape

import requests

APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"

STATUS_ERRORS = {
    400: "Invalid date.",
    403: "Access denied.",
    404: "No APOD found for this date.",
    429: "Rate limit exceeded. Try again later.",
}


class ApodError(Exception):
    """Raised when APOD data cannot be fetched."""


def clean_html(text):
    """Remove HTML tags from text."""
    return unescape(re.sub(r"<[^>]+>", "", text or "")).strip()


def fetch_apod_data(apod_date: date) -> dict:
    url = f"{APOD_URL}/{apod_date.strftime('%y%m%d')}"

    try:
        response = requests.get(url, timeout=(3, 10))
    except requests.exceptions.Timeout:
        raise ApodError("Request timed out.") from None
    except requests.exceptions.RequestException:
        raise ApodError("Could not connect to NASA.") from None

    status = response.status_code
    if status != 200:
        raise ApodError(STATUS_ERRORS.get(status, f"Unexpected status {status}."))

    try:
        data = response.json()
    except ValueError:
        raise ApodError("NASA returned invalid JSON.") from None

    if not isinstance(data, dict):
        raise ApodError("Unexpected response format.")

    for field in ("title", "date", "media_type", "url"):
        if not data.get(field):
            raise ApodError(f"Missing field: {field}")

    return {
        "title": data["title"],
        "date": data["date"],
        "media_type": data["media_type"],
        "url": data["url"],
        "hdurl": data.get("hdurl"),
        "copyright": clean_html(data.get("copyright")),
        "explanation": clean_html(data.get("explanation")),
    }