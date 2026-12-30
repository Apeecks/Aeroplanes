import json
import runpy
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from src.auxiliary_func import (
    add_aeroplanes_sort,
    add_obj_work_aeroplanes,
    api_name,
    get_top_aeroplanes,
    print_aeroplanes,
    user_interaction,
)
from src.work_aeroplanes import WorkAeroplanes


def test_add_obj(test_opensky_rows: list, test_aeroplanes_dict: list) -> None:
    result = add_aeroplanes_sort(test_opensky_rows)
    assert result == test_aeroplanes_dict
    aeroplanes = add_obj_work_aeroplanes(result)
    assert len(aeroplanes) == 3
    assert aeroplanes == WorkAeroplanes.list_aeroplanes
    assert aeroplanes[0].icao24 == "abc001"
    assert aeroplanes[1].altitude == 9000
    assert aeroplanes[2].velocity is None
    assert aeroplanes[2].altitude is None


@pytest.mark.parametrize("data", [None, [None], [[]], [[1, 2]]])
def test_invalid_api_rows(data: Any) -> None:
    with pytest.raises(ValueError):
        add_aeroplanes_sort(data)


def test_invalid_object_data() -> None:
    with pytest.raises(ValueError):
        add_obj_work_aeroplanes([{}])
    with pytest.raises(ValueError):
        add_obj_work_aeroplanes([None])
    with pytest.raises(ValueError):
        api_name("unknown")


def test_top_and_print(test_aeroplanes_dict: list, capsys: Any) -> None:
    add_obj_work_aeroplanes(test_aeroplanes_dict)
    sorted_aeroplanes = WorkAeroplanes.altitude_sort()
    assert [x.icao24 for x in get_top_aeroplanes(sorted_aeroplanes, 1)] == ["abc002"]
    assert [x.icao24 for x in get_top_aeroplanes(sorted_aeroplanes, 10)] == ["abc002", "abc001"]
    print_aeroplanes(sorted_aeroplanes)
    output = capsys.readouterr().out
    assert output.index("TEST2") < output.index("TEST1")
    assert "TEST3" not in output
    print_aeroplanes([])
    assert capsys.readouterr().out == "Самолеты не найдены\n"


@pytest.mark.parametrize("top_n", [0, -1, "2", True])
def test_invalid_top_n(top_n: Any) -> None:
    with pytest.raises(ValueError):
        get_top_aeroplanes([], top_n)


@patch("src.API.API.load_data_aeroplanes")
@patch("builtins.input")
def test_user_interaction(
    mock_input: Any, mock_load: Any, tmp_path: Path, monkeypatch: Any, capsys: Any,
    test_opensky_rows: list, test_aeroplanes_dict: list,
) -> None:
    monkeypatch.chdir(tmp_path)
    assert not (tmp_path / "data").exists()
    mock_input.side_effect = ["", "Spain", "text", "0", "-1", "2", "United States"]
    mock_load.return_value = test_opensky_rows
    user_interaction()

    output = capsys.readouterr().out
    assert "Введите непустое название страны" in output
    assert output.count("Введите целое число больше нуля") == 3
    mock_load.assert_called_once_with("Spain")
    top_output, filter_output = output.split("Самолеты со страной регистрации United States:")
    assert top_output.index("TEST2") < top_output.index("TEST1")
    assert "TEST3" not in top_output
    assert "TEST2" in filter_output and "TEST3" in filter_output
    assert "TEST1" not in filter_output
    assert json.loads((tmp_path / "data/aeroplanes.json").read_text(encoding="utf-8")) == test_aeroplanes_dict


@patch("src.API.API.load_data_aeroplanes", return_value=[])
@patch("builtins.input", return_value="Spain")
def test_user_no_aeroplanes(
    mock_input: Any, mock_load: Any, tmp_path: Path, monkeypatch: Any, capsys: Any,
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    user_interaction()
    assert "В выбранной области самолеты не найдены" in capsys.readouterr().out
    assert json.loads((tmp_path / "data/aeroplanes.json").read_text(encoding="utf-8")) == []


@patch("src.API.API.load_data_aeroplanes", side_effect=ValueError("Ошибка API"))
@patch("builtins.input", return_value="Spain")
def test_user_api_error(mock_input: Any, mock_load: Any, capsys: Any) -> None:
    user_interaction()
    assert "Ошибка: Ошибка API" in capsys.readouterr().out


@patch("src.API.API.load_data_aeroplanes")
@patch("builtins.input", return_value="Spain")
def test_user_file_error(mock_input: Any, mock_load: Any, capsys: Any, test_opensky_rows: list) -> None:
    mock_load.return_value = test_opensky_rows
    with patch("src.Utils.Utils.json_dump", side_effect=OSError("Нет доступа")):
        user_interaction()
    assert "Ошибка: Нет доступа" in capsys.readouterr().out


@patch("src.auxiliary_func.user_interaction")
def test_main(mock_user_interaction: Any) -> None:
    runpy.run_module("main", run_name="__main__")
    mock_user_interaction.assert_called_once_with()
