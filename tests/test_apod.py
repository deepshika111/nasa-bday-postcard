import json
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests

from apod import fetch_apod_data

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "apod_image.json"


@pytest.fixture
def apod_fixture():
    with open(FIXTURE_PATH, encoding="utf-8") as file:
        return json.load(file)


def make_response(status_code, data=None):
    response = Mock()
    response.status_code = status_code
    response.text = "Test response"

    if data is not None:
        response.json.return_value = data

    return response


@patch("apod.requests.get")
def test_fetch_apod_success(mock_get, apod_fixture):
    mock_get.return_value = make_response(200, apod_fixture)

    result = fetch_apod_data(date(2026, 12, 26))

    assert result["title"] == "The Milky Way"
    assert result["date"] == "2026-12-26"
    assert result["media_type"] == "image"
    assert result["url"] == "https://example.com/milky-way.jpg"
    assert result["hdurl"] == "https://example.com/milky-way-hd.jpg"


@patch("apod.requests.get")
def test_fetch_apod_404(mock_get):
    mock_get.return_value = make_response(404)

    with pytest.raises(FileNotFoundError):
        fetch_apod_data(date(2026, 12, 26))


@patch("apod.requests.get")
def test_fetch_apod_server_error(mock_get):
    mock_get.return_value = make_response(500)

    with pytest.raises(RuntimeError):
        fetch_apod_data(date(2026, 12, 26))


@patch("apod.requests.get")
def test_fetch_apod_timeout(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout

    with pytest.raises(TimeoutError):
        fetch_apod_data(date(2026, 12, 26))


@patch("apod.requests.get")
def test_fetch_apod_missing_required_field(
    mock_get,
    apod_fixture,
):
    incomplete_data = apod_fixture.copy()
    del incomplete_data["title"]

    mock_get.return_value = make_response(200, incomplete_data)

    with pytest.raises(ValueError, match="title"):
        fetch_apod_data(date(2026, 12, 26))
