from typing import Any

from src.Utils import Utils
from src.work_aeroplanes import WorkAeroplanes


def api_name(name_api: str) -> Any:
    from src.API import API

    if name_api == "opensky-network.org":
        return API()
    raise ValueError("Такого сервиса нет")


def add_aeroplanes_sort(list_aeroplanes: list) -> list:
    """
    Отбирает нужные данные из ответа OpenSky
    """
    if type(list_aeroplanes) is not list:
        raise ValueError("Некорректный список самолетов")

    list_dict_sort = []
    for x in list_aeroplanes:
        if type(x) is not list or len(x) < 10:
            raise ValueError("Некорректные данные о самолете")

        dict_aeroplanes = {
            "icao24": x[0],
            "callsign": x[1],
            "origin_country": x[2],
            "velocity": x[9],
            "altitude": x[7],
        }
        list_dict_sort.append(dict_aeroplanes)
    return list_dict_sort


def add_obj_work_aeroplanes(list_dict_aeroplanes: list) -> list:
    """
    Создает объекты класса WorkAeroplanes
    """
    result = []
    for x in list_dict_aeroplanes:
        try:
            aeroplane = WorkAeroplanes(
                x["icao24"], x["callsign"], x["origin_country"], x["velocity"], x["altitude"]
            )
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"Некорректные данные о самолете: {error}") from error
        result.append(aeroplane)
    return result


def get_top_aeroplanes(aeroplanes: list, top_n: int) -> list:
    """
    Возвращает первые N самолетов из отсортированного списка
    """
    if type(top_n) is not int or top_n <= 0:
        raise ValueError("Количество самолетов должно быть положительным целым числом")
    return aeroplanes[:top_n]


def print_aeroplanes(aeroplanes: list) -> None:
    """
    Выводит информацию о самолетах
    """
    if not aeroplanes:
        print("Самолеты не найдены")
    for aeroplane in aeroplanes:
        print(aeroplane)


def user_interaction() -> Any:
    filename_user = "data/aeroplanes.json"
    WorkAeroplanes.list_aeroplanes.clear()
    print("Данные: OpenSky Network, © OpenStreetMap contributors")

    while True:
        country = input("Введите название страны: ").strip()
        if country:
            break
        print("Введите непустое название страны")

    try:
        api = api_name("opensky-network.org")
        api_load = api.load_data_aeroplanes(country)
        list_dict_aeroplanes = add_aeroplanes_sort(api_load)
        add_obj_work_aeroplanes(list_dict_aeroplanes)
        utils_filename = Utils(filename_user)
        utils_filename.json_dump(list_dict_aeroplanes)
    except (ValueError, TypeError, OSError) as error:
        print(f"Ошибка: {error}")
        return

    print(f"\nДанные сохранены в {filename_user}\n")
    if not WorkAeroplanes.list_aeroplanes:
        print("В выбранной области самолеты не найдены")
        return

    while True:
        try:
            top_n = int(input("Введите количество самолетов для вывода в топ N: "))
            top_aeroplanes = get_top_aeroplanes(WorkAeroplanes.altitude_sort(), top_n)
            break
        except ValueError:
            print("Введите целое число больше нуля")

    print(f"\nТоп {top_n} самолетов по высоте:")
    print_aeroplanes(top_aeroplanes)

    country_sort = input("Введите страну регистрации, Enter — пропустить: ").strip()
    if country_sort:
        print(f"\nСамолеты со страной регистрации {country_sort}:")
        print_aeroplanes(WorkAeroplanes.country_sort(country_sort))
