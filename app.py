from datetime import date
from functools import lru_cache
from io import BytesIO

import requests
from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image

from apod import ApodError, fetch_apod_data
from validation import get_apod_date

MAX_IMAGE_SIZE = (1800, 1800)

app = FastAPI(title="Birthday Postcard")


@lru_cache(maxsize=256)
def load_apod(apod_date):
    return fetch_apod_data(apod_date)


@lru_cache(maxsize=32)
def load_image(apod_date):
    """Download NASA's picture and shrink it so the page loads fast."""
    url = load_apod(apod_date)["hdurl"]
    if not url:
        raise ApodError("NASA has no picture for this date.")

    try:
        response = requests.get(url, timeout=(3, 30))
        response.raise_for_status()

        image = Image.open(BytesIO(response.content))
        image.draft("RGB", MAX_IMAGE_SIZE)  # decode big JPEGs with less memory
        image = image.convert("RGB")
        image.thumbnail(MAX_IMAGE_SIZE)
    except (requests.RequestException, OSError, Image.DecompressionBombError):
        raise ApodError("NASA's picture could not be loaded.") from None

    output = BytesIO()
    image.save(output, "JPEG", quality=88)
    return output.getvalue()


@app.get("/api/apod")
def get_apod(birthday: date):
    if birthday > date.today():
        raise HTTPException(400, "Birthday cannot be in the future.")

    apod_date = get_apod_date(birthday)

    try:
        return {**load_apod(apod_date), "apod_date": apod_date.isoformat()}
    except ApodError as error:
        raise HTTPException(502, str(error)) from None


@app.get("/api/image")
def get_image(apod_date: date):
    try:
        image = load_image(apod_date)
    except ApodError as error:
        raise HTTPException(502, str(error)) from None

    # Keep the picture for a day in the browser and a year on the CDN.
    headers = {"Cache-Control": "public, max-age=86400, s-maxage=31536000"}
    return Response(image, media_type="image/jpeg", headers=headers)


# Keep this last so it does not hide the API routes.
app.mount("/", StaticFiles(directory="static", html=True))
