from math import isfinite
from typing import Any


class WorkAeroplanes:
    """
    Класс для работы с самолетами
    """

    list_aeroplanes: list = []
    __slots__ = ("__icao24", "__callsign", "__origin_country", "__velocity", "__altitude")

    def __init__(
        self,
        icao24: str,
        callsign: str | None,
        origin_country: str,
        velocity: float | None,
        altitude: float | None,
    ):
        self.__icao24 = icao24
        self.__callsign = callsign
        self.__origin_country = origin_country
        self.__velocity = velocity
        self.__altitude = altitude

        self.__data_validation()
        self.__icao24 = self.__icao24.strip()
        self.__callsign = self.__callsign.strip() if self.__callsign else "Не указан"
        if self.__callsign == "":
            self.__callsign = "Не указан"
        self.__origin_country = self.__origin_country.strip()
        WorkAeroplanes.list_aeroplanes.append(self)

    @property
    def icao24(self) -> str:
        return self.__icao24

    @property
    def callsign(self) -> str:
        return self.__callsign or "Не указан"

    @property
    def origin_country(self) -> str:
        return self.__origin_country

    @property
    def velocity(self) -> float | None:
        return self.__velocity

    @property
    def altitude(self) -> float | None:
        return self.__altitude

    def __str__(self) -> str:
        velocity = f"{self.velocity} м/с" if self.velocity is not None else "не указана"
        altitude = f"{self.altitude} м" if self.altitude is not None else "не указана"
        return f"{self.callsign}, {self.origin_country}, скорость: {velocity}, высота: {altitude}"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}({self.icao24}, {self.callsign}, {self.origin_country},"
            f" {self.velocity}, {self.altitude})"
        )

    def __gt__(self, other: Any) -> Any:
        """
        Сравнивает самолеты по высоте
        """
        if not isinstance(other, WorkAeroplanes):
            return NotImplemented
        if self.altitude is None or other.altitude is None:
            raise ValueError("Для сравнения нужна высота обоих самолетов")
        return self.altitude > other.altitude

    def compare_velocity(self, other: Any) -> bool:
        """
        Проверяет, выше ли скорость этого самолета
        """
        if not isinstance(other, WorkAeroplanes):
            raise TypeError("Сравнивать можно только самолеты")
        if self.velocity is None or other.velocity is None:
            raise ValueError("Для сравнения нужна скорость обоих самолетов")
        return self.velocity > other.velocity

    def __data_validation(self) -> None:
        """
        Проверка данных
        """
        for value in (self.__icao24, self.__origin_country):
            if not isinstance(value, str):
                raise TypeError("Код самолета и страна должны быть строками")
            if value.strip() == "":
                raise ValueError("Код самолета и страна не должны быть пустыми")

        if self.__callsign is not None and not isinstance(self.__callsign, str):
            raise TypeError("Позывной должен быть строкой или None")

        for number in (self.__velocity, self.__altitude):
            if number is not None:
                if type(number) not in (int, float):
                    raise TypeError("Скорость и высота должны быть числами или None")
                if not isfinite(number):
                    raise ValueError("Скорость и высота должны быть конечными числами")

        if self.__velocity is not None and self.__velocity < 0:
            raise ValueError("Скорость не может быть отрицательной")

    @staticmethod
    def altitude_sort() -> list:
        """
        Сортирует самолеты с известной высотой по убыванию
        """
        list_sort: list = [plane for plane in WorkAeroplanes.list_aeroplanes if plane.altitude is not None]
        return sorted(list_sort, key=lambda plane: plane.altitude, reverse=True)

    @staticmethod
    def country_sort(country: str) -> list:
        """
        Отбирает самолеты по стране регистрации
        """
        if not isinstance(country, str):
            raise TypeError("Название страны должно быть строкой")
        return [
            plane
            for plane in WorkAeroplanes.list_aeroplanes
            if plane.origin_country.lower() == country.strip().lower()
        ]
