
import requests

from datetime import date


APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"


# Build APOD URL
def build_apod_url(apod_date: date):
    date_code = apod_date.strftime("%y%m%d")
    return f"{APOD_URL}/{date_code}"


# Fetch APOD data
def fetch_apod_data(apod_date: date):

    url = build_apod_url(apod_date)

    try:
        response = requests.get(
            url,
            timeout=(3, 10)
        )

    except requests.exceptions.Timeout:
        raise TimeoutError("Request to NASA APOD API timed out.")

    except requests.exceptions.ConnectionError:
        raise ConnectionError("Failed to connect to NASA APOD API.")

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"API request failed: {e}")

    # Handle HTTP errors
    if response.status_code == 400:
        raise ValueError("Bad Request: Invalid date.")

    elif response.status_code == 403:
        raise PermissionError("Access denied.")

    elif response.status_code == 404:
        raise FileNotFoundError(
            "APOD data not found for the requested date."
        )

    elif response.status_code == 429:
        raise RuntimeError("Rate limit exceeded. Try again later.")

    elif response.status_code != 200:
        raise RuntimeError(
            f"Unexpected error. Status code: {response.status_code}, "
            f"Response: {response.text}"
        )

    # Parse JSON response
    try:
        data = response.json()

    except ValueError:
        raise ValueError("Failed to parse JSON response from NASA APOD API.")

    # Validate response structure
    if not isinstance(data, dict):
        raise ValueError("Invalid response format. Expected a JSON object.")

    required_fields = [
        "title",
        "date",
        "media_type",
        "url"
    ]

    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(
                f"Missing required field '{field}' in the response data."
            )

    # Optional fields
    hdurl = data.get("hdurl")
    copyright = data.get("copyright")
    thumbnail_url = data.get("thumbnail_url")

    # Return validated data
    return {
        "title": data["title"],
        "date": data["date"],
        "media_type": data["media_type"],
        "url": data["url"],
        "hdurl": hdurl,
        "copyright": copyright,
        "thumbnail_url": thumbnail_url
    }
