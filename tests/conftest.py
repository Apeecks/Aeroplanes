from typing import Any

import pytest

from src.work_aeroplanes import WorkAeroplanes


@pytest.fixture(autouse=True)
def clear_class_work() -> Any:
    WorkAeroplanes.list_aeroplanes.clear()
    try:
        yield
    finally:
        WorkAeroplanes.list_aeroplanes.clear()


@pytest.fixture
def test_opensky_rows() -> list:
    return [
        ["abc001", "TEST1", "Spain", 0, 0, -3.0, 40.0, 1000, False, 200],
        ["abc002", "TEST2", "United States", 0, 0, -3.0, 40.0, 9000, False, 250],
        ["abc003", "TEST3", "United States", 0, 0, -3.0, 40.0, None, True, None],
    ]


@pytest.fixture
def test_aeroplanes_dict() -> list:
    return [
        {"icao24": "abc001", "callsign": "TEST1", "origin_country": "Spain", "velocity": 200, "altitude": 1000},
        {
            "icao24": "abc002", "callsign": "TEST2", "origin_country": "United States",
            "velocity": 250, "altitude": 9000,
        },
        {
            "icao24": "abc003", "callsign": "TEST3", "origin_country": "United States",
            "velocity": None, "altitude": None,
        },
    ]
