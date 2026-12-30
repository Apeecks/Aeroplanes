import json
from json import JSONDecodeError
from pathlib import Path
from typing import Any

from src.Abstract import AbstractUtils


class Utils(AbstractUtils):

    def __init__(self, filename: str = "data/aeroplanes.json"):
        self.__filename = filename

    def json_dump(self, info: list) -> Any:
        """
        Сохранение самолетов в json файл, без дубликата
        """
        if type(info) is not list or any(type(item) is not dict for item in info):
            raise ValueError("Данные для записи должны быть списком словарей")

        existing_data = self.json_load()
        new_data = [item for item in info if item not in existing_data]
        existing_data.extend(new_data)

        Path(self.__filename).parent.mkdir(parents=True, exist_ok=True)
        with open(self.__filename, "w", encoding="utf-8") as f:
            json.dump(existing_data, f, indent=4, ensure_ascii=False)

    def json_load(self, country: str = "") -> list:
        """
        Возвращает все данные или самолеты выбранной страны регистрации
        """
        if type(country) is not str:
            raise ValueError("Страна регистрации должна быть строкой")

        try:
            with open(self.__filename, encoding="utf-8") as f:
                result = json.load(f)
        except (FileNotFoundError, JSONDecodeError):
            return []

        if type(result) is not list or any(type(item) is not dict for item in result):
            raise ValueError("В файле должен находиться список самолетов")

        if country.strip():
            return [
                item for item in result
                if str(item.get("origin_country", "")).strip().lower() == country.strip().lower()
            ]
        return result

    def json_remove(self, icao24: str) -> Any:
        """
        Удаляет записи о выбранном самолете по его коду ICAO24
        """
        if type(icao24) is not str or not icao24.strip():
            raise ValueError("Укажите код самолета")

        existing_data = self.json_load()
        result = [item for item in existing_data if item.get("icao24") != icao24.strip()]

        Path(self.__filename).parent.mkdir(parents=True, exist_ok=True)
        with open(self.__filename, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
