import csv
import os

input_file = "/Users/shutynik/Downloads/05f308c7ea05461f944287bffc2d6000.csv"
output_file = "/Users/shutynik/Downloads/sorted_transactions_december.csv"

def parse_amount(amount_str):
    try:
        # Убираем возможные кавычки и пробелы
        amount_str = amount_str.replace('"', '').replace(' ', '').strip()
        # Заменяем запятую на точку
        return float(amount_str.replace(',', '.'))
    except (ValueError, AttributeError):
        return 0.0

try:
    # Используем utf-16 так как обнаружили BOM ff fe
    with open(input_file, mode='r', encoding='utf-16', newline='') as infile:
        # Используем DictReader для работы по именам колонок
        # В файле разделитель табуляция
        reader = csv.DictReader(infile, delimiter='\t')
        header = reader.fieldnames
        
        if not header:
            print("❌ Ошибка: Не удалось прочитать заголовок файла.")
        else:
            # Читаем все данные
            rows = list(reader)
            
            sort_key = 'Сумма операции'
            
            if sort_key in header:
                # Сортируем по 'Сумма операции' (9-я колонка)
                rows.sort(key=lambda x: parse_amount(x.get(sort_key, '0')), reverse=True)
                
                # Записываем результат в utf-8 для удобства дальнейшей работы
                with open(output_file, mode='w', encoding='utf-8', newline='') as outfile:
                    writer = csv.DictWriter(outfile, fieldnames=header, delimiter='\t')
                    writer.writeheader()
                    writer.writerows(rows)
                
                print(f"✅ Файл успешно отсортирован и сохранен в: {output_file}")
                print(f"Всего строк обработано: {len(rows)}")
                # Покажем топ-3 для проверки
                print("\nТоп-3 транзакции по сумме:")
                for i, row in enumerate(rows[:3]):
                    print(f"{i+1}. Номер: {row.get('Номер')}, Сумма: {row.get(sort_key)} {row.get('Валюта операции')}")
            else:
                print(f"❌ Колонка '{sort_key}' не найдена. Доступные колонки: {header}")

except Exception as e:
    import traceback
    print(f"❌ Ошибка: {e}")
    traceback.print_exc()
