from pathlib import Path


def create_postcard(apod_data, image_name, output_dir):
    """Create a Markdown postcard for an APOD date."""

    title = apod_data.get("title") or "Untitled"
    apod_date = apod_data.get("date") or "Unknown date"

    # Prefer the credit key, with copyright as a fallback.
    credit = apod_data.get("credit") or apod_data.get("copyright") or "NASA / APOD"

    # Remove extra spaces and line breaks from the credit.
    credit = " ".join(credit.split())

    explanation = apod_data.get("explanation") or "No explanation available."

    # Link to the original image when available.
    source_url = (
        apod_data.get("hdurl") or apod_data.get("url") or "https://apod.nasa.gov/apod/"
    )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    postcard_path = output_dir / "postcard.md"

    if image_name:
        media_content = f"""**Image:** {image_name}

**Source:** {source_url}

![APOD image]({image_name})"""
    else:
        media_content = f"""**Source:** {source_url}

No downloadable image is available for this date.
[View the NASA Astronomy Picture of the Day]({source_url})"""

    content = f"""# {title}

*On your birthday, the sky showed something extraordinary.*

**Date:** {apod_date}

**Credit:** {credit}

{media_content}

## Explanation

{explanation}
"""

    postcard_path.write_text(content, encoding="utf-8")

    return postcard_path
