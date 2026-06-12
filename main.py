import csv
import re
from collections import defaultdict

# Читаем адресную книгу в формате CSV в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Сохраняем заголовки и данные
headers = contacts_list[0]
data = contacts_list[1:]


# Функция для нормализации телефона
def normalize_phone(phone):
    # Удаляем все нецифровые символы, кроме '+' в начале
    cleaned = re.sub(r'[^\d+]', '', phone)

    # Если номер начинается с 8, заменяем на +7
    if cleaned.startswith('8'):
        cleaned = '+7' + cleaned[1:]
    elif not cleaned.startswith('+7'):
        # Если номер не начинается с +7, возвращаем как есть
        return phone

    # Извлекаем основной номер и добавочный, если есть
    match = re.match(r'\+7(\d{3})(\d{3})(\d{2})(\d{2})(?:доб\.?\s*(\d+))?', cleaned)
    if match:
        groups = match.groups()
        if groups[4]:  # Есть добавочный
            return f"+7({groups[0]}){groups[1]}-{groups[2]}-{groups[3]} доб.{groups[4]}"
        else:
            return f"+7({groups[0]}){groups[1]}-{groups[2]}-{groups[3]}"
    return phone  # Возвращаем исходный, если не удалось нормализовать


# Обрабатываем данные: разделяем ФИО и нормализуем телефоны
processed_contacts = []
for contact in data:
    # Разделяем первые три поля (Ф, И, О)
    full_name = ' '.join(contact[:3]).split()

    lastname = full_name[0] if len(full_name) > 0 else ''
    firstname = full_name[1] if len(full_name) > 1 else ''
    surname = full_name[2] if len(full_name) > 2 else ''

    # Заполняем остальные поля
    organization = contact[3] if len(contact) > 3 else ''
    position = contact[4] if len(contact) > 4 else ''
    phone = contact[5] if len(contact) > 5 else ''
    email = contact[6] if len(contact) > 6 else ''
    # Нормализуем телефон
    normalized_phone = normalize_phone(phone)
    processed_contacts.append([
        lastname, firstname, surname,
        organization, position, normalized_phone, email
    ])

# Объединяем дубликаты по ФИО
merged_contacts = defaultdict(lambda: ['', '', '', '', '', '', ''])
for contact in processed_contacts:
    key = (contact[0], contact[1])  # Ключ — фамилия и имя
    existing = merged_contacts[key]
    # Обновляем поля, если они пустые или новые данные лучше
    for i in range(2, 7):  # От отчества до email
        if not existing[i] and contact[i]:
            existing[i] = contact[i]

# Преобразуем обратно в список
result_contacts = [list(key) + value[2:] for key, value in merged_contacts.items()]
# Добавляем заголовки
result_contacts.insert(0, headers)

# Сохраняем получившиеся данные в другой файл
with open("phonebook_1.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(result_contacts)
print ("phonebook_1.csv")
