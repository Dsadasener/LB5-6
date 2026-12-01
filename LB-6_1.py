import csv
import os

DEFAULT_INPUT_FILE = "gdp_growth_2019.csv"
DEFAULT_OUTPUT_FILE = "search_results_gdp.csv"
COUNTRY_COL = "Country Name"
YEAR_COL = "Year"
INDICATOR_COL = "GDP per capita growth (%)"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nНатисніть Enter, щоб повернутися в меню...")


def ensure_csv_extension(filename):
    if not filename.lower().endswith(".csv"):
        return filename + ".csv"
    return filename


def load_csv_data(filename):
    try:
        with open(filename, "r", encoding="utf-8-sig") as infile:
            reader = csv.DictReader(infile, delimiter=";")
            fieldnames = reader.fieldnames

            if not fieldnames:
                print(f"\n[Помилка] Файл '{filename}' порожній.")
                return None, None

            if COUNTRY_COL not in fieldnames or INDICATOR_COL not in fieldnames:
                print(f"\n[Помилка] У файлі '{filename}' відсутні необхідні колонки.")
                print(f"Очікуються: '{COUNTRY_COL}', '{INDICATOR_COL}'")
                print(f"Знайдені колонки: {', '.join(fieldnames)}")
                return None, None

            rows = list(reader)
            return fieldnames, rows

    except FileNotFoundError:
        print(f"\n[Помилка] Файл '{filename}' не знайдено. Перевірте назву або розташування файлу.")
    except (IOError, OSError) as e:
        print(f"\n[Помилка] Не вдалося відкрити файл '{filename}': {e}")
    except Exception as e:
        print(f"\n[Помилка] Неочікувана помилка під час читання: {e}")

    return None, None


def save_to_csv(filename, fieldnames, results):
    filename = ensure_csv_extension(filename)
    try:
        with open(filename, "w", newline="", encoding="utf-8-sig") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames, delimiter=";")
            writer.writeheader()
            writer.writerows(results)
        print(f"\n[OK] Збережено записів: {len(results)} -> файл '{filename}'")
        return True
    except (IOError, OSError) as e:
        print(f"\n[Помилка] Не вдалося записати у файл '{filename}': {e}")
        return False


def format_indicator(value):
    try:
        return f"{float(value):.2f}%"
    except (ValueError, TypeError):
        return str(value)


def print_results_table(rows, limit=None):
    display_rows = rows[:limit] if limit else rows

    print()
    print(f"{'№':<4} | {'Країна':<42} | {'Рік':<6} | {'ВВП на душу (%)'}")
    print("-" * 76)

    for idx, row in enumerate(display_rows, start=1):
        country = row.get(COUNTRY_COL, "N/A")
        if len(country) > 42:
            country = country[:39] + "..."
        year = row.get(YEAR_COL, "2019")
        value = format_indicator(row.get(INDICATOR_COL, "N/A"))
        print(f"{idx:<4} | {country:<42} | {year:<6} | {value}")

    print("-" * 76)
    if limit and len(rows) > limit:
        print(f"Показано перші {limit} із {len(rows)} записів.")


def search_in_data(rows):
    print("=== Пошук за назвою країни ===")
    print("Підказка: вводьте англійською, можна кілька через кому (наприклад: Ukraine, Poland).")
    print("Введіть '0', щоб повернутися в меню.")

    while True:
        query = input("\nЗапит для пошуку: ").strip()
        if query == "0":
            return None

        terms = [term.strip().lower() for term in query.split(",") if term.strip()]
        if not terms:
            print("[Помилка] Запит порожній. Введіть хоча б одну назву країни.")
            continue

        results = []
        for row in rows:
            country_name = row.get(COUNTRY_COL, "").strip().lower()
            if any(term in country_name for term in terms):
                results.append(row)

        if not results:
            print(f"\nЗа запитом '{query}' нічого не знайдено. Спробуйте іншу назву.")
            continue

        return results


def change_files_menu(current_input, current_output):
    print("=== Налаштування файлів ===")
    print("Натисніть Enter без введення тексту, щоб залишити поточне значення.\n")

    new_input = input(f"Вхідний файл [{current_input}]: ").strip()
    if new_input:
        current_input = ensure_csv_extension(new_input)

    new_output = input(f"Вихідний файл [{current_output}]: ").strip()
    if new_output:
        current_output = ensure_csv_extension(new_output)

    print(f"\n[OK] Активні файли: вхідний='{current_input}', вихідний='{current_output}'")
    return current_input, current_output


def main():
    input_file = DEFAULT_INPUT_FILE
    output_file = DEFAULT_OUTPUT_FILE

    while True:
        clear_screen()
        print("=" * 60)
        print("   ПОШУК ДАНИХ У CSV (GDP per capita growth, 2019)")
        print("=" * 60)
        print(f"  Вхідний файл:  {input_file}")
        print(f"  Вихідний файл: {output_file}")
        print("-" * 60)
        print("  1. Знайти дані за назвою країни та зберегти у CSV")
        print("  2. Переглянути список доступних країн у файлі")
        print("  3. Змінити вхідний або вихідний файл")
        print("  0. Вийти з програми")
        print("=" * 60)

        choice = input("Оберіть дію (0-3): ").strip()

        if choice == "1":
            clear_screen()
            fieldnames, rows = load_csv_data(input_file)
            if not rows:
                pause()
                continue

            results = search_in_data(rows)
            if not results:
                continue

            clear_screen()
            print(f"Знайдено записів: {len(results)}")
            print_results_table(results)

            save_choice = input(
                f"\nЗберегти у '{output_file}'? "
                "(Enter — так, інша назва — новий файл, 'n' — не зберігати): "
            ).strip()

            if save_choice.lower() == "n":
                print("Збереження скасовано.")
            elif save_choice == "":
                save_to_csv(output_file, fieldnames, results)
            else:
                target_file = ensure_csv_extension(save_choice)
                if save_to_csv(target_file, fieldnames, results):
                    output_file = target_file

            pause()

        elif choice == "2":
            clear_screen()
            _, rows = load_csv_data(input_file)
            if rows:
                limit_input = input(
                    f"У файлі {len(rows)} записів. Скільки показати? (Enter — перші 20, 'all' — усі): "
                ).strip().lower()

                clear_screen()
                if limit_input == "all":
                    print_results_table(rows)
                elif limit_input.isdigit() and int(limit_input) > 0:
                    print_results_table(rows, limit=int(limit_input))
                else:
                    print_results_table(rows, limit=20)

            pause()

        elif choice == "3":
            clear_screen()
            input_file, output_file = change_files_menu(input_file, output_file)
            pause()

        elif choice == "0":
            clear_screen()
            print("Роботу програми завершено.")
            break

        else:
            print("\n[Помилка] Невірний пункт меню. Введіть цифру від 0 до 3.")
            pause()


if __name__ == "__main__":
    main()