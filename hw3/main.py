# === ВАРИАНТ ===
# ДЗ3 · вариант для: Gul-Dmitriy
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "api": "Europe/Lisbon",
    "gateway": "Europe/Paris",
    "queue": "Europe/Helsinki",
    "storage": "Europe/Prague",
    "worker": "Asia/Tokyo",
}
# === КОНЕЦ ВАРИАНТА ===

import json  # Записываем словари и списки в формате JSON
import re  # Ищет группы цифр в сообщениях
from datetime import datetime, timezone  # Разбор даты и перевод времени в UTC
from pathlib import Path  # Пути к файлам и папкам
from zoneinfo import ZoneInfo  # Учитывает перевод часов в разных городах

BASE_DIR = Path(__file__).resolve().parent  # Папка, в которой лежит main.py
LOGS_DIR = BASE_DIR / "logs"  # Папка logs рядом со скриптом
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")  # Допустимые уровни событий


def parse_line(line: str) -> tuple[datetime, str, str]:  # Разбираем одну запись лога
    parts = line.strip().split(" | ", 2)  # Обрезаем края и сохраняем « | » внутри сообщения
    if len(parts) != 3:  # Для распаковки нужны ровно три поля
        raise ValueError("Ожидались время, уровень и непустое сообщение")  # Передаём причину в except

    timestamp, level, message = parts  # Слева направо идут время, уровень и текст
    if level not in LEVELS:  # Регистр важен, поэтому Error и ERROR различаются
        raise ValueError(f"Неизвестный уровень {level!r}")  # !r показывает значение в кавычках

    return datetime.fromisoformat(timestamp), level, message  # При неверной дате возникнет ValueError


levels = {}  # Сколько раз встретился каждый уровень
for level in LEVELS:  # В отчёт попадут и уровни без событий
    levels[level] = 0  # Начинаем подсчёт с нуля

moscow_zone = ZoneInfo("Europe/Moscow")  # Все ошибки группируем по московскому времени
errors_by_hour_msk = {}  # Счётчики по часам суток
for hour in range(24):  # Перебираем часы от 0 до 23
    errors_by_hour_msk[f"{hour:02d}"] = 0  # Ключи состоят из двух цифр, например "04"

errors_by_pattern = {}  # Частота каждого шаблона ошибки
timestamps = []  # Метки времени со всех серверов
bad_lines = []  # Файл, номер строки и причина для каждой повреждённой записи

for file in sorted(LOGS_DIR.glob("*.log")):  # Читаем файлы по алфавиту для порядка в bad_lines
    server = file.stem  # Из имени api.log получаем ключ api
    server_zone = ZoneInfo(SERVER_TIMEZONES[server])  # Часовой пояс сервера из варианта
    previous_utc = None  # У каждого файла своя последовательность событий
    data = file.read_bytes()  # Читаем файл с диска один раз

    try:  # Сначала пробуем обе разновидности UTF-8
        text = data.decode("utf-8-sig")  # Убираем метку BOM, если она есть
    except UnicodeDecodeError:  # Эти байты не удалось прочитать как UTF-8
        text = data.decode("cp1251")  # Пробуем оставшуюся по условию кодировку

    for number, line in enumerate(text.splitlines(), start=1):  # Нумеруем строки как в редакторе
        if not line.strip():  # Пустая строка или одни пробельные символы
            continue  # Пустые строки пропускаем без записи в bad_lines

        try:  # Ошибку одной записи обрабатываем отдельно от остальных
            dt, level, message = parse_line(line)  # Получаем дату, уровень и сообщение
        except ValueError as error:  # Сюда попадут ошибки формата, уровня и даты
            reason = str(error)  # Сохраняем текст ошибки для отчёта
            print(file.name, number, reason)  # Показываем, где искать повреждённую запись
            bad_lines.append({  # Добавляем в список один словарь на каждую ошибку
                "file": file.name,  # Имя файла без пути
                "line_no": number,  # Номер в исходном файле с учётом пустых строк
                "reason": reason,  # Что помешало разобрать запись
            })  # Здесь заканчивается описание одной повреждённой строки
            continue  # Исключаем эту запись из статистики

        if dt.tzinfo is None:  # Без смещения в логе время считается местным
            dt = dt.replace(tzinfo=server_zone, fold=0)  # Сначала берём первое вхождение часа
            utc_time = dt.astimezone(timezone.utc)  # Переводим местное время в UTC
            if previous_utc is not None and utc_time < previous_utc:  # Время пошло назад
                second_utc = dt.replace(fold=1).astimezone(timezone.utc)  # Проверяем повтор часа
                if second_utc >= previous_utc:  # Второй вариант сохраняет порядок событий
                    utc_time = second_utc  # Берём время после перевода часов
        else:  # В строке уже есть Z или смещение, например +02:00
            utc_time = dt.astimezone(timezone.utc)  # Учитываем смещение из самой записи

        previous_utc = utc_time  # Точка отсчёта для следующей записи без смещения
        timestamps.append(utc_time)  # Для поиска простоя нужны события всех уровней
        levels[level] += 1  # Прибавляем одно событие к счётчику его уровня

        if level == "ERROR":  # Для статистики по часам и шаблонам берём только ERROR
            moscow_time = utc_time.astimezone(moscow_zone)  # Узнаём время события в Москве
            hour = moscow_time.strftime("%H")  # Одинаковые часы разных дней считаем вместе
            errors_by_hour_msk[hour] += 1  # Увеличиваем счётчик выбранного часа
            pattern = re.sub(r"\d+", "<N>", message)  # Каждую группу цифр заменяем на <N>
            errors_by_pattern[pattern] = errors_by_pattern.get(pattern, 0) + 1  # Новый шаблон получит 1

sorted_errors = sorted(  # Сортируем шаблоны после обработки всех файлов
    errors_by_pattern.items(),  # Каждая пара содержит текст шаблона и число повторений
    key=lambda item: (-item[1], item[0]),  # Сначала по убыванию частоты, при равенстве по алфавиту
)  # Получаем список пар в нужном порядке
top_errors = sorted_errors[:5]  # Берём до пяти самых частых шаблонов

timestamps.sort()  # Собираем события всех серверов в хронологическом порядке
max_gap = 0  # Длительность самого долгого простоя в секундах
gap_start = None  # Пока нет пары событий, начало простоя неизвестно
gap_end = None  # Конец найдём вместе с началом

for i in range(1, len(timestamps)):  # У второго события уже есть предыдущее
    start = timestamps[i - 1]  # Более ранняя метка в паре
    end = timestamps[i]  # Следующая метка по времени
    gap = (end - start).total_seconds()  # Переводим разницу между датами в секунды
    if gap_start is None or gap > max_gap:  # При равенстве сохраняем самый ранний промежуток
        max_gap = gap  # Запоминаем длительность
        gap_start = start  # Последнее событие перед простоем
        gap_end = end  # Первое событие после простоя

print("Событий по уровням", levels)  # Показываем все пять счётчиков
print("Всего событий", len(timestamps))  # Одна метка на каждую разобранную запись
print("Повреждённых строк", len(bad_lines))  # Считаем только ошибки разбора
print("Ошибок по часам МСК", errors_by_hour_msk)  # Распределение ERROR по 24 часам
print("Топ-5 ошибок", top_errors)  # Шаблоны и число повторений
if gap_start is not None and gap_end is not None:  # Для расчёта простоя нужны хотя бы два события
    print("Самый долгий простой в секундах", int(max_gap))  # Показываем целые секунды
    print("Начало по Москве", gap_start.astimezone(moscow_zone))  # Переводим начало из UTC
    print("Конец по Москве", gap_end.astimezone(moscow_zone))  # Переводим конец из UTC
else:  # Разобрали меньше двух записей
    print("Для расчёта простоя нужно хотя бы два события.")  # Объясняем, почему нет дат

start_msk = ""  # Если событий меньше двух, даты останутся пустыми
end_msk = ""  # Для конца промежутка тоже нужна пара событий
if gap_start is not None and gap_end is not None:  # Проверяем, что нашли обе границы
    start_msk = gap_start.astimezone(moscow_zone).isoformat()  # Начало по Москве в виде строки
    end_msk = gap_end.astimezone(moscow_zone).isoformat()  # Конец с указанием смещения от UTC

longest_gap = {  # Объединяем три характеристики одного промежутка
    "start": start_msk,  # Время последней записи перед паузой
    "end": end_msk,  # Время первой записи после паузы
    "seconds": int(max_gap),  # По условию нужны целые секунды
}  # Этот словарь станет частью общего отчёта

report = {  # Собираем пять разделов для автоматической проверки
    "levels": levels,  # Число событий каждого уровня
    "errors_by_hour_msk": errors_by_hour_msk,  # Число ERROR за каждый час по Москве
    "top_errors": top_errors,  # Пары из шаблона ошибки и числа повторений
    "longest_gap": longest_gap,  # Границы паузы и её длительность
    "bad_lines": bad_lines,  # Строки, которые не удалось разобрать
}  # Все данные для JSON собраны

with (BASE_DIR / "report.json").open("w", encoding="utf-8") as output:  # Создаём или перезаписываем файл рядом со скриптом
    json.dump(report, output, ensure_ascii=False, indent=2)  # Сохраняем русские буквы и делаем отступы в два пробела

with (BASE_DIR / "report.txt").open("w", encoding="utf-8") as output:  # Теперь output указывает на текстовый файл
    print("Сводка по логам", file=output)  # Печатаем заголовок в файл
    print(f"Событий — {len(timestamps)}, ERROR — {levels['ERROR']}, CRITICAL — {levels['CRITICAL']}", file=output)  # Главное в одной строке
    if start_msk:  # Непустая строка означает, что промежуток найден
        print(f"Самая долгая пауза в логах — {longest_gap['seconds']} с", file=output)  # Берём длительность из готового словаря
        print(f"{start_msk} → {end_msk} (МСК)", file=output)  # Показываем обе границы
    else:  # В логах меньше двух разобранных событий
        print("Недостаточно событий для расчёта паузы", file=output)  # Объясняем отсутствие дат

    print("\nСамые частые ошибки (ERROR)", file=output)  # Перенос строки отделяет разделы
    if not top_errors:  # Список пуст, если не было ERROR
        print("Ошибок уровня ERROR нет", file=output)  # Поясняем, почему нет списка
    for pattern, count in top_errors:  # Получаем шаблон и количество из каждой пары
        print(f"{count} × {pattern}", file=output)  # Выводим по одному шаблону на строку

    print("\nСобытия по уровням", file=output)  # Заголовок раздела со всеми уровнями
    for level, count in levels.items():  # Берём ключ и значение из словаря
        print(f"{level} — {count}", file=output)  # Например, INFO — 825

    print("\nОшибки ERROR по часам (МСК)", file=output)  # Часы всех дней объединены
    for hour, count in errors_by_hour_msk.items():  # Перебираем все 24 часа
        print(f"{hour}:00 — {count}", file=output)  # Показываем и часы без ошибок

    print(f"\nПовреждённых строк — {len(bad_lines)}", file=output)  # Считаем записи в списке
    for entry in bad_lines:  # Каждая запись представляет собой словарь
        print(f"{entry['file']}, строка {entry['line_no']} — {entry['reason']}", file=output)  # Где искать строку и что с ней случилось
