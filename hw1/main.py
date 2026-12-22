# === ВАРИАНТ ===
# ДЗ1 · вариант для: Gul-Dmitriy
# Календарь вашей планеты. Годы считаются с нулевого.
#
# Високосность: год високосный, если делится на LEAP_A, кроме тех,
# что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
LEAP_A = 7
LEAP_B = 140
LEAP_C = 280

# Месяцы по порядку: (название, дней в обычный год, дней в високосный год).
# Пользователь вводит номер месяца, первый месяц — номер 1.
MONTHS = [
    ("Дегаль", 30, 30),
    ("видина", 27, 27),
    ("Кемель", 38, 40),
    ("Нозуль", 25, 27),
    ("Тёмногамадарь", 32, 32),
    ("Павиль", 23, 23),
    ("ГУРЕЛЬ", 28, 29),
    ("Шовон", 32, 32),
    (" Кужун  ", 26, 26),
    ("Сотир", 34, 34),
    ("Тумунь", 38, 38),
    ("Дигест", 20, 20),
    ("Погера", 34, 34),
    ("Мовуль", 32, 32),
]

# Дни недели по порядку. Сколько названий — столько дней в неделе.
WEEKDAYS = [
    "Рубуд", "Зосоник", "Вобоца", "Пезерник", "Водник", "Нушарник",
]

# Каким днём недели было 1-е число первого месяца года 0:
# индекс в списке WEEKDAYS (считая с нуля).
FIRST_WEEKDAY = 5

# Проверьте себя:
#   год 4760 — високосный, в нём 424 дня;
#   год 1260 — не високосный, в нём 419 дней;
#   1-е число месяца №12 в 2057 году — Водник.
# === КОНЕЦ ВАРИАНТА ===

year = int(input("Введите год: "))
is_leap = year % LEAP_A == 0 and (year % LEAP_B != 0 or year % LEAP_C == 0)
print("Год високосный" if is_leap else "Год обычный")

normal_year_days = 0
leap_year_days = 0
for month in MONTHS:
    normal_year_days += month[1]
    leap_year_days += month[2]

days_in_year = leap_year_days if is_leap else normal_year_days
print()
print(f"Количество дней в году {year}: {days_in_year}")

month_number = int(input("Введите номер месяца: "))
if month_number < 1 or month_number > len(MONTHS):
    print("Такого месяца нет.")
else:
    month_index = month_number - 1
    selected_month = MONTHS[month_index]
    # В каждом месяце под индексом 1 записана длина в обычном году, под 2 — в високосном
    days_index = 2 if is_leap else 1
    days_in_month = int(selected_month[days_index])
    print(f"Количество дней в месяце: {days_in_month}")

    days_before_month = 0
    for month in MONTHS[:month_index]:
        days_before_month += int(month[days_index])

    # Складываем дни всех предыдущих лет, начиная с нулевого
    days_before_year = 0
    for previous_year in range(year):
        previous_is_leap = previous_year % LEAP_A == 0 and (
            previous_year % LEAP_B != 0 or previous_year % LEAP_C == 0
        )
        days_before_year += leap_year_days if previous_is_leap else normal_year_days

    week_length = len(WEEKDAYS)
    first_weekday_index = (FIRST_WEEKDAY + days_before_year + days_before_month) % week_length

    month_name = selected_month[0].strip().capitalize()
    print(f"{month_name} {year}")
    for weekday in WEEKDAYS:
        print(weekday[:3], end=" ")
    print()

    # Под каждый день недели отводим три символа и пробел
    print(" " * (4 * first_weekday_index), end="")
    for day in range(1, days_in_month + 1):
        print(f"{day:<3}", end=" ")
        if (day + first_weekday_index) % week_length == 0 or day == days_in_month:
            print()
