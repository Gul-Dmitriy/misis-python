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
rows = LOG.strip().split("\n") #вывести первую покупку из журнала, сплит n делит на переносы
balance = {} # словарь, где у каждого сначала по нулю
for person in people:
    balance[person] = 0
seen_purchases = set()
payers = set()
participants_in_all = people
for row in rows:
     if ", на всех" in row:
        participants = people
     else:
        has_exclusions = ", все кроме " in row

        separator = ", на "
        if has_exclusions:
            separator = ", все кроме "

        names_text = row.split(separator)[1]
        names = names_text.replace(" и ", ", ").split(", ")

        participants = set()
        for name in names:
            participants.add(ALIASES[name.lower()])

        if has_exclusions:
            participants = people - participants

     if " — " in row:
        after_dash = row.split(" — ")[1]
        amount_text = after_dash.split(", ")[0]
        item = after_dash.split(", ")[1]
     elif " заплатил " in row or " заплатила " in row:
        before_item = row.split(" за ")[0]
        before_item = before_item.replace(" заплатила ", " заплатил ")
        amount_text = before_item.split(" заплатил ")[1]
        item = row.split(" за ")[1].split(", ")[0]
     elif ": " in row:
        after_colon = row.split(": ")[1]
        purchase_text = after_colon.split(", ")[0]

        amount_text = ""
        item = ""
        amount_text = ""
        for char in purchase_text:
            if char in "0123456789.":
                amount_text += char
            elif amount_text == "":
                item += char

        item = item.strip()
               
     for symbol in ["руб", "р", "₽", " "]:
                amount_text = amount_text.replace(symbol, "")
    
     amount_parts = amount_text.split(".")
     amount_in_kopecks = int(amount_parts[0]) * 100
    
     if len(amount_parts) == 2:
                amount_in_kopecks += int(amount_parts[1])
    
     words = row.split()
     payer_key = words[0].replace(":", "").lower()
     payer = ALIASES[payer_key]
     participants_text = ", ".join(sorted(participants))
     purchase_key = (payer, amount_in_kopecks, item.strip().lower(), participants_text)

     if purchase_key in seen_purchases:
         print("Пропускаем повтор:", item)
         continue

     seen_purchases.add(purchase_key)
     payers.add(payer)
     participants_in_all = participants_in_all & participants
     participant_count = len(participants)
     share = amount_in_kopecks // participant_count
     remainder = amount_in_kopecks % participant_count

     print("Базовая доля:", share)
     print("Остаток:", remainder)
     balance[payer] += amount_in_kopecks
     for person in sorted(participants): #распределяем копейки между участниками, начиная с первого в алфавитном порядке
        person_share = share
        if remainder > 0:
            person_share += 1
            remainder -= 1
        balance[person] -= person_share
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