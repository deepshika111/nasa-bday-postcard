from postcard import create_postcard


def test_none_credit_uses_default(tmp_path):
    apod_data = {
        "title": "Space",
        "date": "2026-12-26",
        "copyright": None,
        "explanation": "A beautiful view of space.",
        "url": "https://example.com/image.jpg",
    }

    path = create_postcard(apod_data, "image.jpg", tmp_path)
    content = path.read_text(encoding="utf-8")

    assert "**Credit:** NASA / APOD" in content


def test_credit_line_breaks_are_cleaned(tmp_path):
    apod_data = {
        "title": "Space",
        "date": "2026-12-26",
        "copyright": "Photo by NASA\nand ESA",
        "explanation": "A beautiful view.",
        "url": "https://example.com/image.jpg",
    }

    path = create_postcard(apod_data, "image.jpg", tmp_path)
    content = path.read_text(encoding="utf-8")

    assert "**Credit:** Photo by NASA and ESA" in content


def test_none_image_creates_link_without_image_embed(tmp_path):
    apod_data = {
        "title": "A Space Video",
        "date": "2026-12-26",
        "copyright": None,
        "explanation": "A video about space.",
        "url": "https://example.com/video",
    }

    path = create_postcard(apod_data, None, tmp_path)
    content = path.read_text(encoding="utf-8")

    assert "**Source:** https://example.com/video" in content
    assert "View the NASA Astronomy Picture of the Day" in content
    assert "![APOD image]" not in content
    assert "**Image:** None" not in content
