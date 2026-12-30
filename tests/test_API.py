from typing import Any
from unittest.mock import call, patch

import pytest
import requests

from src.API import API


@patch("src.API.time.sleep")
@patch("src.API.requests.get")
def test_load_data_aeroplanes(mock_get: Any, mock_sleep: Any) -> None:
    test = API()
    aeroplanes = [["a12345", "TEST1 ", "Spain", None, None, -3, 40, 10000, False, 230]]
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.side_effect = [
        [{"boundingbox": ["35", "44", "-10", "5"]}],
        {"states": aeroplanes},
    ]

    assert test.load_data_aeroplanes(" Spain ") == aeroplanes
    assert mock_get.call_args_list == [
        call(
            "https://nominatim.openstreetmap.org/search",
            headers={"User-Agent": "Aeroplanes/0.1"},
            params={"country": "Spain", "format": "json", "limit": 1},
            timeout=10,
        ),
        call(
            "https://opensky-network.org/api/states/all",
            headers={"User-Agent": "Aeroplanes/0.1"},
            params={"lamin": 35.0, "lamax": 44.0, "lomin": -10.0, "lomax": 5.0},
            timeout=10,
        ),
    ]
    mock_sleep.assert_called_once_with(1)


@pytest.mark.parametrize("states", [None, []])
@patch("src.API.time.sleep")
@patch("src.API.API._connect_api")
def test_empty_aeroplanes(mock_connect: Any, mock_sleep: Any, states: Any) -> None:
    test = API()
    test.result = [["old"]]
    mock_connect.side_effect = [{"boundingbox": ["35", "44", "-10", "5"]}], {"states": states}

    assert test.load_data_aeroplanes("Spain") == []
    assert test.result == []


@pytest.mark.parametrize("country", ["", "   ", None, 123])
@patch("src.API.API._connect_api")
def test_invalid_country(mock_connect: Any, country: Any) -> None:
    with pytest.raises(ValueError, match="название страны"):
        API().get_coordinates(country)
    mock_connect.assert_not_called()


@pytest.mark.parametrize("result", [[], {}, None, ["Spain"], [{}]])
@patch("src.API.time.sleep")
@patch("src.API.API._connect_api")
def test_invalid_nominatim_response(mock_connect: Any, mock_sleep: Any, result: Any) -> None:
    mock_connect.return_value = result
    with pytest.raises(ValueError):
        API().get_coordinates("Spain")


@pytest.mark.parametrize(
    "coordinates",
    [
        None,
        "35,44,-10,5",
        ["35", "44", "-10"],
        ["bad", "44", "-10", "5"],
        ["nan", "44", "-10", "5"],
        ["35", "inf", "-10", "5"],
        ["-91", "44", "-10", "5"],
        ["44", "35", "-10", "5"],
        ["35", "44", "-181", "5"],
        ["35", "44", "5", "-10"],
        [False, "44", "-10", "5"],
    ],
)
@patch("src.API.time.sleep")
@patch("src.API.API._connect_api")
def test_invalid_coordinates(mock_connect: Any, mock_sleep: Any, coordinates: Any) -> None:
    mock_connect.return_value = [{"boundingbox": coordinates}]
    with pytest.raises(ValueError, match="координаты"):
        API().get_coordinates("Spain")


@pytest.mark.parametrize("result", [None, [], {}, {"states": "wrong"}, {"states": {}}])
@patch("src.API.API.get_coordinates", return_value=[35, 44, -10, 5])
@patch("src.API.API._connect_api")
def test_invalid_opensky_response(mock_connect: Any, mock_coordinates: Any, result: Any) -> None:
    mock_connect.return_value = result
    with pytest.raises(ValueError, match="OpenSky"):
        API().load_data_aeroplanes("Spain")


@pytest.mark.parametrize("status_code", [403, 429, 500])
@patch("src.API.requests.get")
def test_http_error(mock_get: Any, status_code: int) -> None:
    mock_get.return_value.status_code = status_code
    with pytest.raises(ValueError, match=str(status_code)):
        API()._connect_api()


@pytest.mark.parametrize("error", [requests.Timeout, requests.ConnectionError])
@patch("src.API.requests.get")
def test_connection_error(mock_get: Any, error: Any) -> None:
    mock_get.side_effect = error("Ошибка соединения")
    with pytest.raises(ValueError, match="подключиться"):
        API()._connect_api()


@patch("src.API.requests.get")
def test_invalid_json(mock_get: Any) -> None:
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.side_effect = ValueError("Не JSON")
    with pytest.raises(ValueError, match="JSON"):
        API()._connect_api()
