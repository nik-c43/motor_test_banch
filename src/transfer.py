import csv

def process_csv(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'a', encoding='utf-8', newline='') as outfile:

        reader = csv.reader(infile)
        writer = csv.writer(outfile)
        
        for row in reader:
            if row[0] != 'motor':  # Проверяем, что есть хотя бы две колонки
                try:
                    # Преобразуем значения в числа
                    A = float(row[6])
                    V = float(row[7])
                    
                    # Вычисляем частное с обработкой деления на ноль
                    P = A * V if V != 0 else 'NaN'
                    E = float(row[8]) / P
                    # Создаем новую строку с добавлением результата
                    P = round(P, 3)
                    E = round(E, 3)
                    new_row = row + [P] + [E]
                    writer.writerow(new_row)
                    
                except ValueError:
                    # Если не удалось преобразовать в число, копируем строку как есть
                    writer.writerow(row + ['Error'])
            #else:
                # Если меньше двух колонок, копируем строку без изменений
                #writer.writerow(row)

# Пример использования
input_csv = 'C:/Users/Mi/Documents/motor_test_banch/test_results/records.csv'
output_csv = 'C:/Users/Mi/Documents/motor_test_banch/records.csv'
process_csv(input_csv, output_csv)
print(f"Обработанный файл сохранен как {output_csv}")