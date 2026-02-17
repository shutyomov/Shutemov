import csv
from collections import Counter, defaultdict
from datetime import datetime, date

file_path = "Televet user data для ИИ.csv"

# Структуры для хранения данных сегментов
segments_data = {
    '2. Medium (5-10)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': [], 'genders': [], 'pet_ages': [], 'pet_genders': []},
    '3. High (10-15)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': [], 'genders': [], 'pet_ages': [], 'pet_genders': []},
    '4. Power Users (15+)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': [], 'genders': [], 'pet_ages': [], 'pet_genders': []}
}

def get_segment(consultations):
    try:
        cons = int(consultations)
    except (ValueError, TypeError):
        cons = 0
        
    if cons < 5:
        return None  # Пропускаем Low сегмент
    elif 5 <= cons < 10:
        return '2. Medium (5-10)'
    elif 10 <= cons < 15:
        return '3. High (10-15)'
    else:
        return '4. Power Users (15+)'

def calculate_age(birth_date_str):
    """Возвращает возраст питомца в годах"""
    if not birth_date_str or birth_date_str.strip() == '':
        return None
    try:
        # Формат даты: DD.MM.YYYY
        parts = birth_date_str.strip().split('.')
        if len(parts) == 3:
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
            birth_date = date(year, month, day)
            today = date(2026, 1, 15)  # Текущая дата
            age = (today - birth_date).days / 365.25
            return age
    except:
        return None
    return None

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        
        for row in reader:
            segment = get_segment(row.get('Консультаций', 0))
            if segment is None:
                continue  # Пропускаем Low сегмент
                
            data = segments_data[segment]
            
            # Считаем пользователей и консультации
            try:
                cons_count = int(row.get('Консультаций', 0))
            except:
                cons_count = 0
            data['users'].append(cons_count)
            
            # Питомцев у юзера
            try:
                p_count = int(row.get('Питомцев', 0))
            except:
                p_count = 0
            data['pets_count'].append(p_count)
            
            # Город
            city = row.get('Город', '').strip()
            if city:
                data['cities'].append(city)
                
            # Пол владельца
            gender = row.get('Пол', '').strip()
            if gender:
                data['genders'].append(gender)
                
            # Тариф
            tariff = row.get('Тариф', '').strip()
            if tariff:
                data['tariffs'].append(tariff)
                
            # Питомцы (проход по 32 слотам)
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
                if age is not None and age > 0 and age < 30:  # Фильтр аномалий
                    data['pet_ages'].append(age)

except Exception as e:
    print(f"Error reading file: {e}")

# Вывод детального отчета
print("=" * 70)
print("ДЕТАЛЬНЫЙ АНАЛИЗ СЕГМЕНТОВ TELEVET (MEDIUM, HIGH, POWER USERS)")
print("=" * 70)

for seg_name, data in segments_data.items():
    count = len(data['users'])
    if count == 0:
        continue
    
    total_consultations = sum(data['users'])
    avg_consultations = total_consultations / count
    avg_pets = sum(data['pets_count']) / count if count > 0 else 0
    
    print(f"\n{'=' * 70}")
    print(f"СЕГМЕНТ: {seg_name}")
    print(f"{'=' * 70}")
    
    print(f"\n📊 ОБЩАЯ СТАТИСТИКА:")
    print(f"   Количество пользователей: {count}")
    print(f"   Всего консультаций: {total_consultations}")
    print(f"   Среднее консультаций на юзера: {avg_consultations:.1f}")
    print(f"   Среднее кол-во питомцев: {avg_pets:.2f}")
    
    # Распределение по количеству питомцев
    pets_distribution = Counter(data['pets_count'])
    print(f"\n🐾 РАСПРЕДЕЛЕНИЕ ПО КОЛ-ВУ ПИТОМЦЕВ:")
    for pets, cnt in sorted(pets_distribution.items()):
        pct = (cnt / count) * 100
        bar = "█" * int(pct / 2)
        print(f"   {pets} питомец(ев): {cnt} ({pct:.1f}%) {bar}")
    
    # Пол владельца
    gender_counts = Counter(data['genders'])
    print(f"\n👤 ПОЛ ВЛАДЕЛЬЦА:")
    for g, cnt in gender_counts.most_common():
        pct = (cnt / len(data['genders'])) * 100 if data['genders'] else 0
        print(f"   {g}: {cnt} ({pct:.1f}%)")
    
    # Топ городов (расширенный)
    print(f"\n🏙️ ГЕОГРАФИЯ (ТОП-10 ГОРОДОВ):")
    top_cities = Counter(data['cities']).most_common(10)
    for city, cnt in top_cities:
        pct = (cnt / len(data['cities'])) * 100 if data['cities'] else 0
        print(f"   {city}: {cnt} ({pct:.1f}%)")
    
    # Тарифы (детально)
    print(f"\n💳 ТАРИФЫ:")
    tariff_counts = Counter(data['tariffs'])
    if tariff_counts:
        for t, cnt in tariff_counts.most_common():
            pct = (cnt / count) * 100
            print(f"   {t}: {cnt} ({pct:.1f}%)")
    else:
        print(f"   Данные о тарифах отсутствуют")
    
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
        min_age = min(data['pet_ages'])
        max_age = max(data['pet_ages'])
        
        # Группировка по возрастным категориям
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
        print(f"   Диапазон: {min_age:.1f} - {max_age:.1f} лет")
        print(f"   Распределение по возрастным группам:")
        for group, cnt in age_groups.items():
            pct = (cnt / len(data['pet_ages'])) * 100
            bar = "█" * int(pct / 3)
            print(f"      {group}: {cnt} ({pct:.1f}%) {bar}")
    
    # Топ пород (расширенный)
    print(f"\n🏆 ТОП-15 ПОРОД:")
    top_breeds = Counter(data['breeds']).most_common(15)
    for i, (breed, cnt) in enumerate(top_breeds, 1):
        pct = (cnt / len(data['breeds'])) * 100 if data['breeds'] else 0
        print(f"   {i:2}. {breed}: {cnt} ({pct:.1f}%)")
    
    # Породы собак отдельно
    dog_breeds = [b for b, p in zip(data['breeds'], data['pet_types'] + [''] * (len(data['breeds']) - len(data['pet_types']))) if 'Собака' in str(p) or b in [br for br, _ in Counter(data['breeds']).most_common(50)]]
    
print("\n" + "=" * 70)
print("СРАВНИТЕЛЬНАЯ ТАБЛИЦА СЕГМЕНТОВ")
print("=" * 70)

# Сводная таблица
print(f"\n{'Метрика':<35} | {'Medium (5-10)':<15} | {'High (10-15)':<15} | {'Power (15+)':<15}")
print("-" * 90)

for seg_name, data in segments_data.items():
    count = len(data['users'])
    if count == 0:
        continue

metrics = {}
for seg_name, data in segments_data.items():
    count = len(data['users'])
    if count == 0:
        metrics[seg_name] = {}
        continue
        
    # Считаем метрики
    avg_cons = sum(data['users']) / count
    avg_pets = sum(data['pets_count']) / count
    
    pet_counts = Counter(data['pet_types'])
    total_pets = sum(pet_counts.values())
    cats = sum(cnt for p_type, cnt in pet_counts.items() if 'кошка' in p_type.lower())
    dogs = sum(cnt for p_type, cnt in pet_counts.items() if 'собака' in p_type.lower())
    cat_pct = (cats / total_pets) * 100 if total_pets > 0 else 0
    dog_pct = (dogs / total_pets) * 100 if total_pets > 0 else 0
    
    gender_counts = Counter(data['genders'])
    female_pct = (gender_counts.get('Женский', 0) / len(data['genders'])) * 100 if data['genders'] else 0
    
    avg_age = sum(data['pet_ages']) / len(data['pet_ages']) if data['pet_ages'] else 0
    
    metrics[seg_name] = {
        'count': count,
        'avg_cons': avg_cons,
        'avg_pets': avg_pets,
        'cat_pct': cat_pct,
        'dog_pct': dog_pct,
        'female_pct': female_pct,
        'avg_age': avg_age
    }

# Вывод сводной таблицы
seg_keys = ['2. Medium (5-10)', '3. High (10-15)', '4. Power Users (15+)']
print(f"{'Кол-во пользователей':<35} | {metrics[seg_keys[0]].get('count', 0):<15} | {metrics[seg_keys[1]].get('count', 0):<15} | {metrics[seg_keys[2]].get('count', 0):<15}")
print(f"{'Ср. консультаций':<35} | {metrics[seg_keys[0]].get('avg_cons', 0):<15.1f} | {metrics[seg_keys[1]].get('avg_cons', 0):<15.1f} | {metrics[seg_keys[2]].get('avg_cons', 0):<15.1f}")
print(f"{'Ср. питомцев':<35} | {metrics[seg_keys[0]].get('avg_pets', 0):<15.2f} | {metrics[seg_keys[1]].get('avg_pets', 0):<15.2f} | {metrics[seg_keys[2]].get('avg_pets', 0):<15.2f}")
print(f"{'% Кошки':<35} | {metrics[seg_keys[0]].get('cat_pct', 0):<15.1f} | {metrics[seg_keys[1]].get('cat_pct', 0):<15.1f} | {metrics[seg_keys[2]].get('cat_pct', 0):<15.1f}")
print(f"{'% Собаки':<35} | {metrics[seg_keys[0]].get('dog_pct', 0):<15.1f} | {metrics[seg_keys[1]].get('dog_pct', 0):<15.1f} | {metrics[seg_keys[2]].get('dog_pct', 0):<15.1f}")
print(f"{'% Женщины (владельцы)':<35} | {metrics[seg_keys[0]].get('female_pct', 0):<15.1f} | {metrics[seg_keys[1]].get('female_pct', 0):<15.1f} | {metrics[seg_keys[2]].get('female_pct', 0):<15.1f}")
print(f"{'Ср. возраст питомца (лет)':<35} | {metrics[seg_keys[0]].get('avg_age', 0):<15.1f} | {metrics[seg_keys[1]].get('avg_age', 0):<15.1f} | {metrics[seg_keys[2]].get('avg_age', 0):<15.1f}")
