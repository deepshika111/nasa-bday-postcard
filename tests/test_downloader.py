from datetime import date
from unittest.mock import Mock, patch

import pytest

from downloader import (
    DownloadError,
    build_filename,
    check_file,
    download,
)


def test_query_string_is_not_part_of_extension():
    path = build_filename(
        "https://example.com/photo.jpg?size=large",
        date(2026, 12, 26),
        "Galaxy",
        "image/jpeg",
    )

    assert path.endswith("galaxy.jpg")


def test_php_url_uses_content_type_extension():
    path = build_filename(
        "https://example.com/photo.php",
        date(2026, 12, 26),
        "Galaxy",
        "image/jpeg",
    )

    assert path.endswith("galaxy.jpg")


def test_title_is_cleaned():
    path = build_filename(
        "https://example.com/photo.jpg",
        date(2026, 12, 26),
        "A & B !!",
        "image/jpeg",
    )

    assert path.endswith("a-b.jpg")


def test_empty_title_uses_untitled():
    path = build_filename(
        "https://example.com/photo.jpg",
        date(2026, 12, 26),
        "!!!",
        "image/jpeg",
    )

    assert path.endswith("untitled.jpg")


@patch("downloader.requests.head")
def test_check_file_handles_405(mock_head):
    response = Mock()
    response.status_code = 405
    mock_head.return_value = response

    assert check_file("https://example.com/photo.jpg") == (None, None)


@patch("downloader.requests.head")
def test_check_file_rejects_non_image(mock_head):
    response = Mock()
    response.status_code = 200
    response.headers = {"Content-Type": "text/html"}
    response.history = []
    response.url = "https://example.com/photo.jpg"
    mock_head.return_value = response

    with pytest.raises(DownloadError):
        check_file("https://example.com/photo.jpg")


@patch("downloader.requests.get")
def test_download_rejects_truncated_file(mock_get, tmp_path):
    path = str(tmp_path / "photo.jpg")

    response = Mock()
    response.status_code = 200
    response.headers = {
        "Content-Type": "image/jpeg",
        "Content-Length": "100",
    }
    response.iter_content.return_value = [b"short"]

    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)
    mock_get.return_value = response

    with pytest.raises(DownloadError, match="incomplete"):
        download("https://example.com/photo.jpg", path)

    assert not (tmp_path / "photo.jpg").exists()
    assert not (tmp_path / "photo.jpg.part").exists()
