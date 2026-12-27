import os

from apod import ApodError, fetch_apod_data
from downloader import (
    DownloadError,
    build_filename,
    check_file,
    download,
)
from postcard import create_postcard
from validation import validate_birthday

MAX_SIZE_MB = 20


def output_dir(apod_date):
    """Return the output folder for an APOD date."""
    return os.path.join("output", apod_date.isoformat())


def pick_media_url(apod_data):
    """Return the image URL (a still image for videos)."""
    return apod_data.get("hdurl")


def choose_url_within_limit(url):
    """Ask before downloading a large file."""
    content_type, size_mb = check_file(url)

    if size_mb is not None and size_mb > MAX_SIZE_MB:
        print(f"\nThe file is {size_mb:.2f} MB (limit: {MAX_SIZE_MB} MB).")

        if input("Continue? (y/n): ").strip().lower() != "y":
            print("Download cancelled.")
            return None

    return url, content_type

def get_apod_page_url(apod_data, apod_date):
    """Return the APOD page URL."""

    return (
        apod_data.get("url")
        or f"https://apod.nasa.gov/apod/ap{apod_date.strftime('%y%m%d')}.html"
    )


def save_postcard(apod_data, image_name, apod_date):
    """Create a postcard and handle file-writing errors."""

    try:
        return create_postcard(
            apod_data,
            image_name,
            output_dir(apod_date),
        )

    except OSError:
        print("Couldn't write postcard.")
        return None


def main():

    # Step 1: Get birthday from user.
    birthday = input("Enter your birthday (YYYY-MM-DD): ").strip()

    # Step 2: Validate birthday.
    try:
        apod_date = validate_birthday(birthday)

    except ValueError as error:
        print(f"Invalid birthday: {error}")
        return

    # Step 3: Fetch NASA APOD data and process it.
    try:
        apod_data = fetch_apod_data(apod_date)

        print("\nTitle:", apod_data["title"])
        print("Date:", apod_data["date"])
        print("Media Type:", apod_data["media_type"])

        # Step 4: Choose downloadable media.
        url = pick_media_url(apod_data)

        if url is None:
            if apod_data["media_type"] == "video":
                print("\nNo video thumbnail is available.")
            else:
                print("\nThis media type cannot be downloaded as an image.")

            print(
                "View the APOD here:",
                get_apod_page_url(apod_data, apod_date),
            )

            postcard_path = save_postcard(
                apod_data,
                None,
                apod_date,
            )

            if postcard_path:
                print("\nPostcard saved to:", postcard_path)

            return

        # Step 5: Check file size and choose the final URL.
        selection = choose_url_within_limit(url)

        if selection is None:
            return

        url, content_type = selection

        # Step 6: Build filename.
        path = build_filename(
            url,
            apod_date,
            apod_data["title"],
            content_type or "",
        )

        # Step 7: Download image.
        download(url, path, verbose=True)

        print("\nImage saved to:", path)

        # Step 8: Generate Markdown postcard.
        postcard_path = save_postcard(
            apod_data,
            os.path.basename(path),
            apod_date,
        )

        if postcard_path:
            print("Postcard saved to:", postcard_path)

        print("\nYour birthday postcard is ready!")

    except ApodError as error:
        print(f"\nNASA API error: {error}")

    except DownloadError as error:
        print(f"\nDownload error: {error}")

    except KeyboardInterrupt:
        print("\nCancelled by user.")


if __name__ == "__main__":
    main()
