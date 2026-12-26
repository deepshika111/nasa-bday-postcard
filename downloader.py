
import os
import requests
import mimetypes

from urllib.parse import urlparse


class DownloadError(Exception):
    """Raised when a file cannot be downloaded."""


def check_file(url, verbose=False):
    """Check whether a URL points to an image and return its size and type."""

    try:
        response = requests.head(
            url,
            allow_redirects=True,
            timeout=(3, 10)
        )

        if verbose:
            for hop in response.history:
                print(
                    f"Redirect: {hop.status_code} "
                    f"-> {hop.headers.get('Location')}"
                )

            print(f"Final URL: {response.url}")

        # Some servers do not support HEAD requests.
        if response.status_code in (403, 405):
            return None, None

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        # Check whether the URL points to an image.
        if not content_type.lower().startswith("image/"):
            raise DownloadError(
                "The provided URL does not point to an image."
            )

        content_length = response.headers.get("Content-Length")

        if content_length is None:
            size_mb = None
        else:
            size_mb = int(content_length) / (1024 * 1024)

        return size_mb, content_type

    except DownloadError:
        raise

    except requests.RequestException:
        raise DownloadError(
            "Could not inspect the file URL."
        ) from None

    except (ValueError, TypeError):
        raise DownloadError(
            "The server returned invalid file information."
        ) from None


def build_filename(url, apod_date, title, content_type):
    """Build a safe output path."""

    parsed_url = urlparse(url)

    extension = os.path.splitext(parsed_url.path)[1]

    if not extension:
        extension = mimetypes.guess_extension(
            content_type.split(";")[0].strip()
        )

    if not extension:
        extension = ".img"

    # Make the title safe for use in a filename.
    safe_title = title.lower().replace(" ", "-")

    safe_title = "".join(
        char for char in safe_title
        if char.isalnum() or char == "-"
    )

    safe_title = safe_title[:50].strip("-")

    date_string = apod_date.isoformat()

    output_dir = os.path.join("output", date_string)

    os.makedirs(output_dir, exist_ok=True)

    filename = f"apod_{date_string}_{safe_title}{extension}"

    return os.path.join(output_dir, filename)


def download(url, path, verbose=False):
    """Download an image using streaming and save it safely."""

    part_path = path + ".part"

    try:
        with requests.get(
            url,
            stream=True,
            timeout=(3, 30)
        ) as response:

            if response.status_code != 200:
                raise DownloadError(
                    f"Download failed with status {response.status_code}."
                )

            content_type = response.headers.get("Content-Type", "")

            if not content_type.lower().startswith("image/"):
                raise DownloadError(
                    "The server returned something other than an image."
                )

            content_length = response.headers.get("Content-Length")

            total_bytes = (
                int(content_length)
                if content_length is not None
                else None
            )

            downloaded_bytes = 0

            with open(part_path, "wb") as file:
                for chunk in response.iter_content(
                    chunk_size=64 * 1024
                ):
                    if not chunk:
                        continue

                    file.write(chunk)
                    downloaded_bytes += len(chunk)

                    if verbose and total_bytes:
                        downloaded_mb = downloaded_bytes / (1024 * 1024)
                        total_mb = total_bytes / (1024 * 1024)

                        print(
                            f"\rDownloaded {downloaded_mb:.2f} "
                            f"/ {total_mb:.2f} MB",
                            end=""
                        )

            # Move the completed temporary file to its final location.
            os.replace(part_path, path)

            if verbose and total_bytes:
                print()

    except DownloadError:
        if os.path.exists(part_path):
            os.remove(part_path)

        raise

    except Exception:
        if os.path.exists(part_path):
            os.remove(part_path)

        raise DownloadError(
            "An error occurred while downloading the file."
        ) from None
