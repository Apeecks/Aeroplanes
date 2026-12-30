import time
from math import isfinite
from typing import Any

import requests

from src.Abstract import AbstractAPI


class API(AbstractAPI):
    def __init__(
        self,
        url_nominatim: str = "https://nominatim.openstreetmap.org/search",
        url_opensky: str = "https://opensky-network.org/api/states/all",
    ):
        super().__init__(url_opensky, {})
        self.__url_nominatim = url_nominatim
        self.__url_opensky = url_opensky
        self.result: list = []

    def _connect_api(self) -> Any:
        """
        Подключение к API
        """
        headers = {"User-Agent": "Aeroplanes/0.1"}
        try:
            result_json = requests.get(self.url, headers=headers, params=self.params, timeout=10)
        except requests.RequestException as exc:
            raise ValueError("Не удалось подключиться к API.") from exc

        if result_json.status_code != 200:
            raise ValueError(f"Ошибка API. Status_code: {result_json.status_code}")

        try:
            return result_json.json()
        except ValueError as exc:
            raise ValueError("API вернул некорректный JSON.") from exc

    def get_coordinates(self, country: str) -> list:
        """
        Получение границ страны: юг, север, запад, восток
        """
        if not isinstance(country, str) or not country.strip():
            raise ValueError("Введите название страны.")

        self.url = self.__url_nominatim
        self.params = {"country": country.strip(), "format": "json", "limit": 1}
        time.sleep(1)
        result_json = self._connect_api()

        if not isinstance(result_json, list):
            raise ValueError("Некорректный ответ Nominatim.")
        if not result_json:
            raise ValueError("Страна не найдена.")
        if not isinstance(result_json[0], dict):
            raise ValueError("Некорректный ответ Nominatim.")

        coordinates = result_json[0].get("boundingbox")
        if not isinstance(coordinates, list) or len(coordinates) != 4:
            raise ValueError("Некорректные координаты страны.")

        try:
            if any(isinstance(value, bool) for value in coordinates):
                raise ValueError
            coordinates = [float(value) for value in coordinates]
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("Некорректные координаты страны.") from exc

        if not all(isfinite(value) for value in coordinates):
            raise ValueError("Некорректные координаты страны.")
        if not (-90 <= coordinates[0] <= coordinates[1] <= 90):
            raise ValueError("Некорректные координаты страны.")
        if not (-180 <= coordinates[2] <= coordinates[3] <= 180):
            raise ValueError("Некорректные координаты страны.")

        return coordinates

    def load_data_aeroplanes(self, country: str) -> list:
        """
        Получение самолетов в границах выбранной страны
        """
        coordinates = self.get_coordinates(country)
        self.url = self.__url_opensky
        self.params = {
            "lamin": coordinates[0],
            "lamax": coordinates[1],
            "lomin": coordinates[2],
            "lomax": coordinates[3],
        }
        result_json = self._connect_api()

        if not isinstance(result_json, dict) or "states" not in result_json:
            raise ValueError("Некорректный ответ OpenSky.")
        if result_json["states"] is None:
            self.result = []
        elif isinstance(result_json["states"], list):
            self.result = result_json["states"]
        else:
            raise ValueError("Некорректный ответ OpenSky.")

        return self.result
