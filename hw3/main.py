# Практика по ДЗ3 «Чёрный ящик»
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

import re
from pathlib import Path 
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
BASE_DIR = Path(__file__).parent
LOGS_DIR = BASE_DIR / "logs"
levels = {
    "DEBUG": 0,
    "INFO": 0,
    "WARNING": 0,
    "ERROR": 0,
    "CRITICAL": 0
}
moscow_zone = ZoneInfo("Europe/Moscow")
errors_by_hour_msk = {}
errors_by_pattern = {}
timestamps = []
for hour in range(24):
    errors_by_hour_msk[f"{hour:02d}"] = 0

for file in LOGS_DIR.glob("*.log"):
    server = file.stem
    server_zone = ZoneInfo(SERVER_TIMEZONES[server])
    previous_utc = None
    data = file.read_bytes()

    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1251")

    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        parts = line.split(" | ", 2)

        if len(parts) != 3:
            print(file.name, number, "Некорректная строка")
            continue

        timestamp, level, message = parts

        if message.strip() == "":
            print(file.name, number, "Пустое сообщение")
            continue

        if level not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            print(file.name, number, "Неизвестный уровень", level)
            continue

        try:
            dt = datetime.fromisoformat(timestamp)
        except ValueError:
            print(file.name, number, "Некорректная дата")
            continue
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=server_zone, fold=0)
            utc_time = dt.astimezone(timezone.utc)

            if previous_utc is not None and utc_time < previous_utc:
                second_utc = dt.replace(fold=1).astimezone(timezone.utc)

                if second_utc >= previous_utc:
                    utc_time = second_utc

        else:
            utc_time = dt.astimezone(timezone.utc)

        previous_utc = utc_time
        timestamps.append(utc_time)
        levels[level] += 1
        if level == "ERROR":
            moscow_time = utc_time.astimezone(moscow_zone)
            hour = moscow_time.strftime("%H")
            errors_by_hour_msk[hour] += 1
            pattern = re.sub(r"\d+", "<N>", message)
            errors_by_pattern[pattern] = errors_by_pattern.get(pattern, 0) + 1
print(levels)
print(sum(levels.values()))
print(errors_by_hour_msk)
print(sum(errors_by_hour_msk.values()))
print(errors_by_pattern)
print(sum(errors_by_pattern.values()))

sorted_errors = sorted(
    errors_by_pattern.items(),
    key=lambda item: (-item[1], item[0])
)

top_errors = sorted_errors[:5]

print(top_errors)

timestamps.sort()

print(len(timestamps))
print(timestamps[0])
print(timestamps[-1])
max_gap = 0
gap_start = None
gap_end = None
for i in range(1, len(timestamps)):
    start = timestamps[i - 1]
    end = timestamps[i]

    gap = (end - start).total_seconds()

    if gap_start is None or gap > max_gap:
        max_gap = gap
        gap_start = start
        gap_end = end
print(max_gap)
print(gap_start)
print(gap_end)