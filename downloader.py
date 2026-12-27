import mimetypes
import os
import re
from urllib.parse import urlparse

import requests


class DownloadError(Exception):
    """Raised when a file cannot be downloaded."""


def check_file(url, verbose=False):
    """Check whether a URL points to an image and return its type and size."""
    try:
        response = requests.head(
            url,
            allow_redirects=True,
            timeout=(3, 10),
        )

        if verbose:
            for hop in response.history:
                print(f"Redirect: {hop.status_code} -> {hop.headers.get('Location')}")
            print(f"Final URL: {response.url}")

        # Some servers do not support HEAD requests.
        if response.status_code in (403, 405):
            return None, None

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if not content_type.lower().startswith("image/"):
            raise DownloadError("The provided URL does not point to an image.")

        content_length = response.headers.get("Content-Length")
        size_mb = (
            int(content_length) / (1024 * 1024) if content_length is not None else None
        )

        return content_type, size_mb

    except DownloadError:
        raise
    except requests.exceptions.RequestException:
        raise DownloadError("Could not inspect the file URL.") from None
    except (ValueError, TypeError):
        raise DownloadError("The server returned invalid file information.") from None


def build_filename(url, apod_date, title, content_type):
    """Build a safe output path without creating its directory."""
    content_type = content_type or ""

    parsed_url = urlparse(url)
    extension = os.path.splitext(parsed_url.path)[1].lower()

    valid_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

    if extension not in valid_extensions:
        extension = mimetypes.guess_extension(content_type.split(";")[0].strip())

    if not extension:
        extension = ".img"

    # Replace groups of special characters with one hyphen.
    safe_title = re.sub(
        r"[^a-z0-9]+",
        "-",
        (title or "").lower(),
    ).strip("-")

    if not safe_title:
        safe_title = "untitled"

    safe_title = safe_title[:50].strip("-") or "untitled"

    date_string = apod_date.isoformat()
    output_dir = os.path.join("output", date_string)

    filename = f"apod_{date_string}_{safe_title}{extension}"

    return os.path.join(output_dir, filename)


def download(url, path, verbose=False):
    """Download an image safely using streaming and a temporary file."""
    if os.path.exists(path):
        if verbose:
            print(f"Already downloaded: {path}")
        return path

    part_path = path + ".part"
    completed = False

    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

        with requests.get(
            url,
            stream=True,
            timeout=(3, 30),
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
            total_bytes = int(content_length) if content_length is not None else None

            downloaded_bytes = 0

            with open(part_path, "wb") as file:
                for chunk in response.iter_content(chunk_size=64 * 1024):
                    if not chunk:
                        continue

                    file.write(chunk)
                    downloaded_bytes += len(chunk)

                    if verbose and total_bytes:
                        downloaded_mb = downloaded_bytes / (1024 * 1024)
                        total_mb = total_bytes / (1024 * 1024)

                        print(
                            f"\rDownloaded {downloaded_mb:.2f} / {total_mb:.2f} MB",
                            end="",
                        )

            # Detect incomplete downloads before saving the final file.
            if total_bytes is not None and downloaded_bytes != total_bytes:
                raise DownloadError(
                    "Download incomplete: received "
                    f"{downloaded_bytes} of {total_bytes} bytes."
                )

        os.replace(part_path, path)
        completed = True

        if verbose and total_bytes:
            print()

        return path

    except DownloadError:
        raise
    except requests.exceptions.Timeout:
        raise DownloadError("Download timed out.") from None
    except requests.exceptions.RequestException:
        raise DownloadError("Network error during download.") from None
    except OSError:
        raise DownloadError("Couldn't save the file.") from None
    except (ValueError, TypeError):
        raise DownloadError("The server returned invalid file information.") from None
    finally:
        if not completed and os.path.exists(part_path):
            os.remove(part_path)
