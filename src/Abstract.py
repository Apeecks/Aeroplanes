from abc import ABC, abstractmethod
from typing import Any


class AbstractAPI(ABC):
    """
    Абстрактный класс для работы с API
    """

    def __init__(self, url: str, params: dict):
        self.url = url
        self.params = params

    @abstractmethod
    def _connect_api(self) -> Any:
        pass

    @abstractmethod
    def get_coordinates(self, country: str) -> list:
        """
        Получение координат страны
        """
        pass

    @abstractmethod
    def load_data_aeroplanes(self, country: str) -> list:
        """
        Получение информации о самолетах
        """
        pass


class AbstractUtils(ABC):
    """
    Абстрактный класс для работы с файлами
    """

    @abstractmethod
    def json_dump(self, info: list) -> Any:
        """
        Сохранение данных в json файл
        """
        pass

    @abstractmethod
    def json_load(self, country: str = "") -> list:
        """
        Получение данных из файла по стране регистрации
        """
        pass

    @abstractmethod
    def json_remove(self, icao24: str) -> Any:
        """
        Удаление информации о самолете
        """
        pass
