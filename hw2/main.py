# === ВАРИАНТ ===
# ДЗ2 · вариант для: Gul-Dmitriy
# Журнал трат из общего чата — как есть. Каждая трата делится поровну
# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
Аня — 2353.50 руб, лимонад, все кроме Алексея
Аня: фрукты 1 898.54 руб, на Наталью, Аню
леша заплатил 6910₽ за парковку, на всех
Леша — 3 428.45, аквапарк, все кроме Василия и Лёши
Наташа заплатила 4 080р за ужин, на всех
аня — 2 353.50 р, лимонад, все кроме Алексея
Наташа — 1 007р, бильярд, все кроме васи, Натальи
Наташа: аптека 1 137.00 ₽, на Анну и Лешу
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "алексей": "Алексей", "лёша": "Алексей", "леша": "Алексей",
    "алексея": "Алексей", "лёшу": "Алексей", "лешу": "Алексей",
    "лёши": "Алексей", "леши": "Алексей", "lyosha": "Алексей",
    "анна": "Анна", "аня": "Анна", "анну": "Анна", "аню": "Анна",
    "анны": "Анна", "ани": "Анна", "anya": "Анна",
    "василий": "Василий", "вася": "Василий", "василия": "Василий",
    "васю": "Василий", "васи": "Василий", "vasya": "Василий",
    "наталья": "Наталья", "наташа": "Наталья", "наталью": "Наталья",
    "наташу": "Наталья", "натальи": "Наталья", "наташи": "Наталья",
    "natasha": "Наталья",
}
# === КОНЕЦ ВАРИАНТА ===

people = set(ALIASES.values())
balance = {}
for person in people:
    balance[person] = 0

seen_purchases = set()
payers = set()
participants_in_all = people

for row in LOG.strip().split("\n"):
    # После «на» перечислены участники, после «все кроме» — те, кого исключаем
    has_exclusions = ", все кроме " in row
    separator = ", все кроме " if has_exclusions else ", на "
    purchase, names_text = row.split(separator)

    if names_text == "всех":
        participants = people
    else:
        participants = set()
        names = names_text.replace(" и ", ", ").split(", ")
        for name in names:
            participants.add(ALIASES[name.lower()])
        if has_exclusions:
            participants = people - participants

    payer_key = purchase.split()[0].replace(":", "").lower()
    payer = ALIASES[payer_key]

    if " — " in purchase:
        amount_text, item = purchase.split(" — ")[1].split(", ")
    elif ": " in purchase:
        # В записи «аптека 1 137.00 ₽» название заканчивается перед первой цифрой
        item = ""
        amount_text = ""
        for char in purchase.split(": ")[1]:
            if char in "0123456789.":
                amount_text += char
            elif amount_text == "":
                item += char
    else:
        purchase = purchase.replace(" заплатила ", " заплатил ")
        amount_text, item = purchase.split(" заплатил ")[1].split(" за ")

    for symbol in ["руб", "р", "₽", " "]:
        amount_text = amount_text.replace(symbol, "")

    amount_parts = amount_text.split(".")
    amount_in_kopecks = int(amount_parts[0]) * 100
    if len(amount_parts) == 2:
        kopecks = amount_parts[1]
        if len(kopecks) == 1:
            kopecks += "0"
        amount_in_kopecks += int(kopecks)

    # Порядок имён в сообщении не должен влиять на поиск повторов
    ordered_names = sorted(participants)
    participants_text = ", ".join(ordered_names)
    purchase_key = (payer, amount_in_kopecks, item.strip().lower(), participants_text)
    if purchase_key in seen_purchases:
        continue

    seen_purchases.add(purchase_key)
    payers.add(payer)
    participants_in_all = participants_in_all & participants
    balance[payer] += amount_in_kopecks

    share = amount_in_kopecks // len(participants)
    remainder = amount_in_kopecks % len(participants)
    # Первые по алфавиту получают по одной лишней копейке к своей доле
    for person in ordered_names:
        person_share = share
        if remainder > 0:
            person_share += 1
            remainder -= 1
        balance[person] -= person_share

print("Баланс каждого до переводов (в копейках):")
print(balance)
print("Ни разу не платили:", people - payers)
print("Участвовали во всех тратах:", participants_in_all)

debtors = []
receivers = []

for person in sorted(balance):
    if balance[person] < 0:
        debtors.append(person)
    elif balance[person] > 0:
        receivers.append(person)

transfers = []
debtor_index = 0
receiver_index = 0

while debtor_index < len(debtors) and receiver_index < len(receivers):
    debtor = debtors[debtor_index]
    receiver = receivers[receiver_index]

    # Перевод не может превышать ни долг, ни сумму, которую ждёт получатель
    amount = -balance[debtor]
    if balance[receiver] < amount:
        amount = balance[receiver]

    transfers.append((debtor, receiver, amount))
    balance[debtor] += amount
    balance[receiver] -= amount

    if balance[debtor] == 0:
        debtor_index += 1
    if balance[receiver] == 0:
        receiver_index += 1

print("Переводы:")
for sender, receiver, amount in sorted(transfers):
    print(f"{sender} → {receiver} → {amount / 100:.2f} ₽")
print(balance)
