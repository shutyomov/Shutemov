import pandas as pd
import numpy as np

# Загрузка данных
file_path = "Televet user data для ИИ.csv"
try:
    df = pd.read_csv(file_path, sep=';', encoding='utf-8')
except UnicodeDecodeError:
    df = pd.read_csv(file_path, sep=';', encoding='cp1251')

# Очистка данных
# Заменяем пустые значения в консультациях на 0 и приводим к int
df['Консультаций'] = df['Консультаций'].fillna(0).astype(int)

# Функция сегментации
def get_segment(consultations):
    if consultations < 5:
        return '1. Low (<5)'
    elif 5 <= consultations < 10:
        return '2. Medium (5-10)'
    elif 10 <= consultations < 15:
        return '3. High (10-15)'
    else: # >= 15
        return '4. Power Users (15+)'

df['Segment'] = df['Консультаций'].apply(get_segment)

# Функция для сбора статистики по питомцам (так как данные широкие)
def analyze_pets(segment_df):
    pet_types = []
    breeds = []
    
    # Проходим по всем возможным слотам питомцев (от 1 до 32)
    for i in range(1, 33):
        type_col = f'Тип питомца {i}'
        breed_col = f'Порода {i}'
        
        if type_col in segment_df.columns:
            pet_types.extend(segment_df[type_col].dropna().tolist())
        if breed_col in segment_df.columns:
            breeds.extend(segment_df[breed_col].dropna().tolist())
            
    return pd.Series(pet_types), pd.Series(breeds)

# Анализ по сегментам
segments = ['1. Low (<5)', '2. Medium (5-10)', '3. High (10-15)', '4. Power Users (15+)']

print("=== АНАЛИЗ СЕГМЕНТОВ TELEVET ===\n")

for seg in segments:
    subset = df[df['Segment'] == seg]
    count = len(subset)
    if count == 0:
        continue
        
    percent = (count / len(df)) * 100
    
    print(f"--- СЕГМЕНТ: {seg} ---")
    print(f"Количество пользователей: {count} ({percent:.1f}%)")
    print(f"Среднее кол-во питомцев: {subset['Питомцев'].mean():.2f}")
    
    # Топ городов
    top_cities = subset['Город'].value_counts().head(3)
    cities_str = ", ".join([f"{city} ({cnt})" for city, cnt in top_cities.items()])
    print(f"Топ города: {cities_str}")
    
    # Тарифы
    top_tariffs = subset['Тариф'].value_counts().head(3)
    tariffs_str = ", ".join([f"{t} ({cnt})" for t, cnt in top_tariffs.items()])
    print(f"Топ тарифы: {tariffs_str}")
    
    # Анализ питомцев
    pet_types_series, breeds_series = analyze_pets(subset)
    
    # Соотношение Кошки/Собаки
    cats = len(pet_types_series[pet_types_series.str.contains('Кошка', case=False, na=False)])
    dogs = len(pet_types_series[pet_types_series.str.contains('Собака', case=False, na=False)])
    total_pets = len(pet_types_series)
    
    if total_pets > 0:
        cat_pct = (cats / total_pets) * 100
        dog_pct = (dogs / total_pets) * 100
        print(f"Питомцы: Кошки {cat_pct:.1f}%, Собаки {dog_pct:.1f}%")
    
    # Топ пород
    top_breeds = breeds_series.value_counts().head(5)
    breeds_str = ", ".join([f"{b} ({cnt})" for b, cnt in top_breeds.items()])
    print(f"Топ пород: {breeds_str}")
    print("\n")
