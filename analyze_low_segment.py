import csv
from collections import Counter
from datetime import date

file_path = "Televet user data для ИИ.csv"

# Данные для Low сегмента
data = {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': [], 'genders': [], 'pet_ages': [], 'pet_genders': []}

def calculate_age(birth_date_str):
    if not birth_date_str or birth_date_str.strip() == '':
        return None
    try:
        parts = birth_date_str.strip().split('.')
        if len(parts) == 3:
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
            birth_date = date(year, month, day)
            today = date(2026, 1, 15)
            age = (today - birth_date).days / 365.25
            return age
    except:
        return None
    return None

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        
        for row in reader:
            try:
                cons = int(row.get('Консультаций', 0))
            except:
                cons = 0
            
            if cons >= 5:
                continue  # Только Low сегмент
                
            data['users'].append(cons)
            
            try:
                p_count = int(row.get('Питомцев', 0))
            except:
                p_count = 0
            data['pets_count'].append(p_count)
            
            city = row.get('Город', '').strip()
            if city:
                data['cities'].append(city)
                
            gender = row.get('Пол', '').strip()
            if gender:
                data['genders'].append(gender)
                
            tariff = row.get('Тариф', '').strip()
            if tariff:
                data['tariffs'].append(tariff)
                
            for i in range(1, 33):
                type_key = f'Тип питомца {i}'
                breed_key = f'Порода {i}'
                gender_key = f'Пол {i}'
                birth_key = f'Дата рождения {i}'
                
                p_type = row.get(type_key, '').strip()
                breed = row.get(breed_key, '').strip()
                p_gender = row.get(gender_key, '').strip()
                birth = row.get(birth_key, '').strip()
                
                if p_type:
                    data['pet_types'].append(p_type)
                if breed:
                    data['breeds'].append(breed)
                if p_gender:
                    data['pet_genders'].append(p_gender)
                    
                age = calculate_age(birth)
                if age is not None and age > 0 and age < 30:
                    data['pet_ages'].append(age)

except Exception as e:
    print(f"Error: {e}")

# Вывод
count = len(data['users'])
total_cons = sum(data['users'])
avg_cons = total_cons / count if count > 0 else 0
avg_pets = sum(data['pets_count']) / count if count > 0 else 0

print("=" * 70)
print("СЕГМЕНТ: 1. Low (<5 консультаций) — «Новички»")
print("=" * 70)

print(f"\n📊 ОБЩАЯ СТАТИСТИКА:")
print(f"   Количество пользователей: {count}")
print(f"   Всего консультаций: {total_cons}")
print(f"   Среднее консультаций на юзера: {avg_cons:.1f}")
print(f"   Среднее кол-во питомцев: {avg_pets:.2f}")

# Распределение по количеству питомцев
pets_distribution = Counter(data['pets_count'])
print(f"\n🐾 РАСПРЕДЕЛЕНИЕ ПО КОЛ-ВУ ПИТОМЦЕВ:")
for pets, cnt in sorted(pets_distribution.items())[:10]:
    pct = (cnt / count) * 100
    bar = "█" * int(pct / 2)
    print(f"   {pets} питомец(ев): {cnt} ({pct:.1f}%) {bar}")

# Пол владельца
gender_counts = Counter(data['genders'])
print(f"\n👤 ПОЛ ВЛАДЕЛЬЦА:")
for g, cnt in gender_counts.most_common():
    pct = (cnt / len(data['genders'])) * 100 if data['genders'] else 0
    print(f"   {g}: {cnt} ({pct:.1f}%)")

# Топ городов
print(f"\n🏙️ ГЕОГРАФИЯ (ТОП-10 ГОРОДОВ):")
top_cities = Counter(data['cities']).most_common(10)
for city, cnt in top_cities:
    pct = (cnt / len(data['cities'])) * 100 if data['cities'] else 0
    print(f"   {city}: {cnt} ({pct:.1f}%)")

# Типы питомцев
pet_counts = Counter(data['pet_types'])
total_pets_recorded = sum(pet_counts.values())

print(f"\n🐕 ТИПЫ ПИТОМЦЕВ:")
for p_type, cnt in pet_counts.most_common():
    pct = (cnt / total_pets_recorded) * 100 if total_pets_recorded > 0 else 0
    print(f"   {p_type}: {cnt} ({pct:.1f}%)")

# Пол питомцев
pet_gender_counts = Counter(data['pet_genders'])
print(f"\n⚥ ПОЛ ПИТОМЦЕВ:")
for pg, cnt in pet_gender_counts.most_common():
    pct = (cnt / len(data['pet_genders'])) * 100 if data['pet_genders'] else 0
    print(f"   {pg}: {cnt} ({pct:.1f}%)")

# Возраст питомцев
if data['pet_ages']:
    avg_age = sum(data['pet_ages']) / len(data['pet_ages'])
    
    age_groups = {'Щенок/Котёнок (0-1)': 0, 'Молодой (1-3)': 0, 'Взрослый (3-7)': 0, 'Зрелый (7-10)': 0, 'Пожилой (10+)': 0}
    for age in data['pet_ages']:
        if age < 1:
            age_groups['Щенок/Котёнок (0-1)'] += 1
        elif age < 3:
            age_groups['Молодой (1-3)'] += 1
        elif age < 7:
            age_groups['Взрослый (3-7)'] += 1
        elif age < 10:
            age_groups['Зрелый (7-10)'] += 1
        else:
            age_groups['Пожилой (10+)'] += 1
    
    print(f"\n🎂 ВОЗРАСТ ПИТОМЦЕВ:")
    print(f"   Средний возраст: {avg_age:.1f} лет")
    print(f"   Распределение по возрастным группам:")
    for group, cnt in age_groups.items():
        pct = (cnt / len(data['pet_ages'])) * 100
        bar = "█" * int(pct / 3)
        print(f"      {group}: {cnt} ({pct:.1f}%) {bar}")

# Топ пород
print(f"\n🏆 ТОП-15 ПОРОД:")
top_breeds = Counter(data['breeds']).most_common(15)
for i, (breed, cnt) in enumerate(top_breeds, 1):
    pct = (cnt / len(data['breeds'])) * 100 if data['breeds'] else 0
    print(f"   {i:2}. {breed}: {cnt} ({pct:.1f}%)")

# Метрики для сводной таблицы
cats = sum(cnt for p_type, cnt in pet_counts.items() if 'кошка' in p_type.lower())
dogs = sum(cnt for p_type, cnt in pet_counts.items() if 'собака' in p_type.lower())
cat_pct = (cats / total_pets_recorded) * 100 if total_pets_recorded > 0 else 0
dog_pct = (dogs / total_pets_recorded) * 100 if total_pets_recorded > 0 else 0
female_pct = (gender_counts.get('Женский', 0) / len(data['genders'])) * 100 if data['genders'] else 0

print(f"\n📋 МЕТРИКИ ДЛЯ СВОДНОЙ ТАБЛИЦЫ:")
print(f"   Кол-во пользователей: {count}")
print(f"   Ср. консультаций: {avg_cons:.1f}")
print(f"   Ср. питомцев: {avg_pets:.2f}")
print(f"   % Кошки: {cat_pct:.1f}")
print(f"   % Собаки: {dog_pct:.1f}")
print(f"   % Женщины: {female_pct:.1f}")
print(f"   Ср. возраст питомца: {avg_age:.1f}")
