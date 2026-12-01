import requests
import json
import csv

INDICATOR_CODE = "NY.GDP.PCAP.KD.ZG"
YEAR = "2019"
JSON_FILENAME = "gdp_growth_2019.json"
CSV_FILENAME = "gdp_growth_2019.csv"

def fetch_api_data(indicator, year):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date={year}&format=json&per_page=500"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        if not data or len(data) < 2 or not isinstance(data[1], list) or len(data[1]) == 0:
            raise ValueError("Дані відсутні або мають некоректний формат.")

        return data

    except requests.exceptions.RequestException as e:
        print(f"Помилка виконання HTTP-запиту: {e}")
    except ValueError as ve:
        print(f"Помилка {ve}")
    except json.JSONDecodeError:
        print("Не вдалося декодувати JSON відповідь від сервера.")

    return None


def save_to_json(data, filename):
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        print(f"Дані успішно збережено у файл: {filename}")
    except (IOError, OSError) as e:
        print(f"Помилка запису у файл JSON: {e}")


def convert_and_save_to_csv(data, filename):
    csv_data = []
    records = data[1]

    for item in records:
        if item.get("value") is not None:
            country_name = item.get("country", {}).get("value", "Unknown")
            country_code = item.get("countryiso3code", "")
            year = item.get("date", "")
            value = item.get("value", "")

            csv_data.append([country_name, country_code, year, value])

    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
            writer = csv.writer(file, delimiter=';')
            writer.writerow(["Country Name", "Country Code", "Year", "GDP per capita growth (%)"])
            writer.writerows(csv_data)
        print(f"Дані успішно перетворено та збережено у файл: {filename}")
    except (IOError, OSError) as e:
        print(f"Помилка відкриття або запису файлу CSV: {e}")


def display_results(json_file, csv_file, limit=5):
    print("\n" + "=" * 60)
    print("Виведення результатів(перші 5 записів)")
    print("=" * 60)

    print(f"\n Зміст {json_file}")
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            print(json.dumps(data[1][:limit], ensure_ascii=False, indent=4))
    except (IOError, FileNotFoundError) as e:
        print(f"Помилка читання JSON: {e}")

    print(f"\nЗміст {csv_file}")
    try:
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f, delimiter=';')
            for index, row in enumerate(reader):
                if index > limit:
                    break
                print(" | ".join(row))
    except (IOError, FileNotFoundError) as e:
        print(f"Помилка читання CSV: {e}")

def main():
    print("Початок виконання програми---\n")
    raw_data = fetch_api_data(INDICATOR_CODE, YEAR)

    if raw_data:
        save_to_json(raw_data, JSON_FILENAME)
        convert_and_save_to_csv(raw_data, CSV_FILENAME)
        display_results(JSON_FILENAME, CSV_FILENAME)
    else:
        print("\nПрограму зупинено: немає даних для обробки.")


if __name__ == "__main__":
    main()