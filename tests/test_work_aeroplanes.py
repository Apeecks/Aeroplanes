from typing import Any

import pytest

from src.work_aeroplanes import WorkAeroplanes


def test_work_aeroplanes(capsys: Any) -> None:
    plane = WorkAeroplanes(" abc001 ", " TEST1 ", " Spain ", 200, 10000)

    assert plane.icao24 == "abc001"
    assert plane.callsign == "TEST1"
    assert plane.origin_country == "Spain"
    assert plane.velocity == 200
    assert plane.altitude == 10000
    assert WorkAeroplanes.list_aeroplanes == [plane]

    print(plane)
    c = capsys.readouterr()
    assert c.out == "TEST1, Spain, скорость: 200 м/с, высота: 10000 м\n"

    print(repr(plane))
    c = capsys.readouterr()
    assert c.out == "WorkAeroplanes(abc001, TEST1, Spain, 200, 10000)\n"


def test_compare_aeroplanes() -> None:
    first = WorkAeroplanes("abc001", "TEST1", "Spain", 100, 10000)
    second = WorkAeroplanes("abc002", "TEST2", "Spain", 200, 5000)
    equal = WorkAeroplanes("abc003", "TEST3", "Spain", 100, 10000)

    assert first > second
    assert not second > first
    assert not first > equal
    assert second.compare_velocity(first)
    assert not first.compare_velocity(second)
    assert not first.compare_velocity(equal)
    assert first.__gt__(1) is NotImplemented
    with pytest.raises(TypeError):
        first.compare_velocity(1)


def test_altitude_sort_and_country_sort() -> None:
    first = WorkAeroplanes("abc001", "TEST1", "United States", 150, 4000)
    second = WorkAeroplanes("abc002", "TEST2", "Spain", 200, 10000)
    third = WorkAeroplanes("abc003", "TEST3", "United States", 0, -20)
    unknown = WorkAeroplanes("abc004", "TEST4", "Spain", None, None)

    assert WorkAeroplanes.altitude_sort() == [second, first, third]
    assert WorkAeroplanes.country_sort(" united STATES ") == [first, third]
    assert WorkAeroplanes.country_sort("Spain") == [second, unknown]
    assert WorkAeroplanes.country_sort("Canada") == []
    with pytest.raises(TypeError):
        WorkAeroplanes.country_sort(1)


@pytest.mark.parametrize("callsign", [None, "", "   "])
def test_unknown_data(callsign: str | None) -> None:
    plane = WorkAeroplanes("abc001", callsign, "Spain", None, None)
    known = WorkAeroplanes("abc002", "TEST2", "Spain", 0, 0)

    assert plane.callsign == "Не указан"
    assert plane.velocity is None
    assert plane.altitude is None
    assert str(plane) == "Не указан, Spain, скорость: не указана, высота: не указана"
    assert WorkAeroplanes.altitude_sort() == [known]
    with pytest.raises(ValueError):
        plane > known
    with pytest.raises(ValueError):
        known > plane
    with pytest.raises(ValueError):
        plane.compare_velocity(known)
    with pytest.raises(ValueError):
        known.compare_velocity(plane)


@pytest.mark.parametrize(
    "field, value, error",
    [
        ("icao24", None, TypeError),
        ("icao24", "  ", ValueError),
        ("callsign", 123, TypeError),
        ("origin_country", None, TypeError),
        ("origin_country", "", ValueError),
        ("velocity", "200", TypeError),
        ("velocity", True, TypeError),
        ("velocity", -1, ValueError),
        ("velocity", float("nan"), ValueError),
        ("altitude", False, TypeError),
        ("altitude", "10000", TypeError),
        ("altitude", float("inf"), ValueError),
    ],
)
def test_data_validation(field: str, value: Any, error: type[Exception]) -> None:
    data = {"icao24": "abc001", "callsign": "TEST1", "origin_country": "Spain", "velocity": 100, "altitude": 1000}
    data[field] = value

    with pytest.raises(error):
        WorkAeroplanes(**data)
    assert WorkAeroplanes.list_aeroplanes == []


def test_attributes_are_read_only() -> None:
    plane = WorkAeroplanes("abc001", "TEST1", "Spain", 100, 1000)

    with pytest.raises(AttributeError):
        plane.altitude = -100
    with pytest.raises(AttributeError):
        plane.origin_country = "Canada"
    assert plane.altitude == 1000
    assert plane.origin_country == "Spain"
