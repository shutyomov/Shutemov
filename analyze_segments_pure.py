import csv
from collections import Counter, defaultdict

file_path = "Televet user data для ИИ.csv"

# Структуры для хранения данных сегментов
segments_data = {
    '1. Low (<5)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': []},
    '2. Medium (5-10)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': []},
    '3. High (10-15)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': []},
    '4. Power Users (15+)': {'users': [], 'pets_count': [], 'cities': [], 'tariffs': [], 'pet_types': [], 'breeds': []}
}

def get_segment(consultations):
    try:
        cons = int(consultations)
    except (ValueError, TypeError):
        cons = 0
        
    if cons < 5:
        return '1. Low (<5)'
    elif 5 <= cons < 10:
        return '2. Medium (5-10)'
    elif 10 <= cons < 15:
        return '3. High (10-15)'
    else:
        return '4. Power Users (15+)'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        # Проверка диалекта или чтение первой строки для заголовков
        reader = csv.DictReader(f, delimiter=';')
        
        for row in reader:
            segment = get_segment(row.get('Консультаций', 0))
            data = segments_data[segment]
            
            # Считаем пользователей
            data['users'].append(1)
            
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
                
            # Тариф
            tariff = row.get('Тариф', '').strip()
            if tariff:
                data['tariffs'].append(tariff)
                
            # Питомцы (проход по 32 слотам)
            # Формат заголовков: "Тип питомца 1", "Порода 1", etc.
            for i in range(1, 33):
                type_key = f'Тип питомца {i}'
                breed_key = f'Порода {i}'
                
                p_type = row.get(type_key, '').strip()
                breed = row.get(breed_key, '').strip()
                
                if p_type:
                    data['pet_types'].append(p_type)
                if breed:
                    data['breeds'].append(breed)

except Exception as e:
    print(f"Error reading file: {e}")

# Вывод отчета
print("=== АНАЛИЗ СЕГМЕНТОВ TELEVET (PURE PYTHON) ===\n")

total_users = sum(len(s['users']) for s in segments_data.values())

for seg_name, data in segments_data.items():
    count = len(data['users'])
    if count == 0:
        continue
        
    percent = (count / total_users) * 100 if total_users > 0 else 0
    avg_pets = sum(data['pets_count']) / count if count > 0 else 0
    
    print(f"--- СЕГМЕНТ: {seg_name} ---")
    print(f"Количество пользователей: {count} ({percent:.1f}%)")
    print(f"Среднее кол-во питомцев: {avg_pets:.2f}")
    
    # Топ городов
    top_cities = Counter(data['cities']).most_common(3)
    cities_str = ", ".join([f"{city} ({cnt})" for city, cnt in top_cities])
    print(f"Топ города: {cities_str}")
    
    # Тарифы
    top_tariffs = Counter(data['tariffs']).most_common(3)
    tariffs_str = ", ".join([f"{t} ({cnt})" for t, cnt in top_tariffs])
    print(f"Топ тарифы: {tariffs_str}")
    
    # Типы питомцев
    pet_counts = Counter(data['pet_types'])
    total_pets_recorded = sum(pet_counts.values())
    
    cats = sum(cnt for p_type, cnt in pet_counts.items() if 'кошка' in p_type.lower())
    dogs = sum(cnt for p_type, cnt in pet_counts.items() if 'собака' in p_type.lower())
    
    if total_pets_recorded > 0:
        cat_pct = (cats / total_pets_recorded) * 100
        dog_pct = (dogs / total_pets_recorded) * 100
        print(f"Питомцы: Кошки {cat_pct:.1f}%, Собаки {dog_pct:.1f}%")
        
    # Топ пород
    top_breeds = Counter(data['breeds']).most_common(5)
    breeds_str = ", ".join([f"{b} ({cnt})" for b, cnt in top_breeds])
    print(f"Топ пород: {breeds_str}")
    print("\n")
