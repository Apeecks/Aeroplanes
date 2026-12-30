import json
from pathlib import Path

import pytest

from src.Abstract import AbstractUtils
from src.Utils import Utils


def test_json_dump_and_load(tmp_path: Path, test_aeroplanes_dict: list) -> None:
    filename = tmp_path / "aeroplanes.json"
    utils = Utils(str(filename))
    assert isinstance(utils, AbstractUtils)
    assert utils.json_load() == []

    utils.json_dump(test_aeroplanes_dict)
    utils.json_dump(test_aeroplanes_dict)
    assert utils.json_load() == test_aeroplanes_dict
    assert json.loads(filename.read_text(encoding="utf-8")) == test_aeroplanes_dict
    assert utils.json_load("  united states  ") == test_aeroplanes_dict[1:]
    assert utils.json_load("France") == []


def test_json_remove(tmp_path: Path, test_aeroplanes_dict: list) -> None:
    utils = Utils(str(tmp_path / "aeroplanes.json"))
    utils.json_dump(test_aeroplanes_dict)
    utils.json_remove("abc002")
    assert utils.json_load() == [test_aeroplanes_dict[0], test_aeroplanes_dict[2]]

    utils.json_remove("unknown")
    assert len(utils.json_load()) == 2
    utils.json_remove("abc001")
    utils.json_remove("abc003")
    assert utils.json_load() == []
    assert json.loads((tmp_path / "aeroplanes.json").read_text(encoding="utf-8")) == []


def test_empty_and_incorrect_json(tmp_path: Path) -> None:
    filename = tmp_path / "aeroplanes.json"
    utils = Utils(str(filename))
    filename.write_text("", encoding="utf-8")
    assert utils.json_load() == []
    filename.write_text("invalid json", encoding="utf-8")
    assert utils.json_load() == []
    filename.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        utils.json_load()
    filename.write_text("[1]", encoding="utf-8")
    with pytest.raises(ValueError):
        utils.json_load()


def test_invalid_arguments(tmp_path: Path) -> None:
    utils = Utils(str(tmp_path / "aeroplanes.json"))
    with pytest.raises(ValueError):
        utils.json_dump({})
    with pytest.raises(ValueError):
        utils.json_dump([1])
    with pytest.raises(ValueError):
        utils.json_load(None)
    with pytest.raises(ValueError):
        utils.json_remove("")


def test_abstract_utils() -> None:
    with pytest.raises(TypeError):
        AbstractUtils()


def test_json_dump_without_directory(tmp_path: Path, test_aeroplanes_dict: list) -> None:
    filename = tmp_path / "data" / "aeroplanes.json"
    assert not filename.parent.exists()

    utils = Utils(str(filename))
    utils.json_dump(test_aeroplanes_dict)

    assert json.loads(filename.read_text(encoding="utf-8")) == test_aeroplanes_dict


def test_json_remove_without_directory(tmp_path: Path) -> None:
    filename = tmp_path / "data" / "aeroplanes.json"
    assert not filename.parent.exists()

    utils = Utils(str(filename))
    utils.json_remove("abc001")

    assert json.loads(filename.read_text(encoding="utf-8")) == []
