import string
import random
import re
from pathlib import Path
import csv
from datetime import datetime

# Словарь для транслитерации русских букв на английскую раскладку
TRANSLIT_DICT = {
    'а': 'f', 'б': ',', 'в': 'd', 'г': 'u', 'д': 'l', 'е': 't', 'ё': '`',
    'ж': ';', 'з': 'p', 'и': 'b', 'й': 'q', 'к': 'r', 'л': 'k', 'м': 'v',
    'н': 'y', 'о': 'j', 'п': 'g', 'р': 'h', 'с': 'c', 'т': 'n', 'у': 'e',
    'ф': 'a', 'х': '[', 'ц': 'w', 'ч': 'x', 'ш': 'i', 'щ': 'o', 'ъ': ']',
    'ы': 's', 'ь': 'm', 'э': "'", 'ю': '.', 'я': 'z'
}


def translit_text(text):
    """
    Транслитерирует русский текст, как если бы он был введен на английской раскладке.
    :param text: Исходный текст на русском языке.
    :return: Транслитерированный текст.
    """
    return ''.join(TRANSLIT_DICT.get(char.lower(), char) for char in text)

def translit_password(password):
    """
    Транслитерирует пароль, сохраняя заглавные буквы.
    :param password: Исходный пароль.
    :return: Транслитерированный пароль с сохранением заглавных букв.
    """
    result = []
    for char in password:
        if char.isupper():
            # Если символ заглавный, транслитерируем и делаем заглавным
            result.append(translit_text(char).upper())
        else:
            # Иначе просто транслитерируем
            result.append(translit_text(char))
    return ''.join(result)

def contains_punctuation(text):
    """
    Проверяет, содержит ли текст знаки пунктуации.
    :param text: Текст для проверки.
    :return: True, если текст содержит знаки пунктуации, иначе False.
    """
    return any(char in string.punctuation for char in text)

def generate_password(word, length=4):
    """
    Генерирует пароль, состоящий из переданного слова и случайных цифр.
    :param word: Базовое слово для пароля.
    :param length: Количество случайных цифр.
    :return: Сгенерированный пароль.
    """
    digits = string.digits
    password = word + "".join(random.choice(digits) for _ in range(length))
    return password

def choose_word_with_neighbors(filename, context_words=2):
    """
    Выбирает случайное слово и соседние слова из текста.
    Все слова (основное и соседние) должны состоять минимум из 2 символов.
    Транслитерированные версии слов не должны содержать знаков пунктуации.
    :param filename: Имя файла с текстом.
    :param context_words: Количество соседних слов с каждой стороны.
    :return: Кортеж (список слов, полная строка).
    """
    path = Path(filename)
    if not path.exists():
        raise FileNotFoundError(f"Файл {filename} не найден.")

    with open(path, "r", encoding="utf-8") as file:
        text = file.read().strip()
        words = [re.sub(r'[^\w\s]+', '', word.lower()) for word in text.split()]
        words = [word for word in words if len(word) >= 2]  # Фильтруем короткие слова

        if len(words) < (2 * context_words + 1):
            raise ValueError(f"Файл содержит недостаточно слов для выбора контекста.")

        while True:
            # Выбираем случайное слово, учитывая контекст
            index = random.randint(context_words, len(words) - context_words - 1)
            chosen_words = words[index - context_words : index + context_words + 1]

            # Проверяем, что все слова в выбранной строке состоят минимум из 2 символов
            if all(len(word) >= 2 for word in chosen_words):
                # Проверяем, что транслитерированные версии слов не содержат знаков пунктуации
                if not any(contains_punctuation(translit_text(word)) for word in chosen_words):
                    full_sentence = " ".join(chosen_words)  # Полная строка для запоминания
                    return chosen_words, full_sentence

def sum_first_two_chars(words):
    """
    Берет первые два символа каждого слова и объединяет их.
    :param words: Список слов.
    :return: Объединенная строка.
    """
    return "".join(word[:2].capitalize() for word in words)

def generate_unique_passwords(filename, users, context_words=2):
    """
    Генерирует уникальные пароли для заданного количества пользователей.
    :param filename: Имя файла с текстом.
    :param users: Количество пользователей.
    :param context_words: Количество соседних слов с каждой стороны.
    :return: Список кортежей (пароль, полная строка).
    """
    unique_passwords = set()
    results = []
    while len(unique_passwords) < users:
        chosen_words, full_sentence = choose_word_with_neighbors(filename, context_words)
        rupass = sum_first_two_chars(chosen_words)  # Основа пароля
        if rupass not in unique_passwords:
            unique_passwords.add(rupass)
            password = generate_password(rupass)  # Пароль с цифрами
            results.append((password, full_sentence))
    return results

def read_users_from_csv(input_filename):
    """
    Читает имена пользователей из CSV-файла.
    :param input_filename: Имя входного файла.
    :return: Список имен пользователей.
    """
    users = []
    with open(input_filename, mode="r", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader)  # Пропускаем заголовок
        for row in reader:
            if row:  # Проверяем, что строка не пустая
                users.append(row[0])  # Предполагаем, что имена находятся в первом столбце
    return users

def save_users_and_passwords_to_csv(users, passwords_with_sentences, output_filename):
    """
    Сохраняет имена пользователей, пароли и исходные строки в CSV-файл.
    :param users: Список имен пользователей.
    :param passwords_with_sentences: Список кортежей (пароль, полная строка).
    :param output_filename: Имя выходного файла.
    """
    if len(users) != len(passwords_with_sentences):
        raise ValueError("Количество пользователей и паролей не совпадает.")

    with open(output_filename, mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Username", "Password", "Source Sentence","Translit Password"])  # Заголовки столбцов
        for user, (password, sentence) in zip(users, passwords_with_sentences):
            translit_password_result = translit_password(password)  # Транслитерируем пароль с сохранением заглавных букв
            writer.writerow([user, password, sentence, translit_password_result])

def main():
    input_filename = "users.csv"  # Файл с именами пользователей
    text_filename = "pushkin.txt"  # Файл с текстом для генерации паролей

    try:
        # Читаем имена пользователей из CSV-файла
        users = read_users_from_csv(input_filename)
        print("Имена пользователей:", users)

        # Генерируем пароли и исходные строки
        passwords_with_sentences = generate_unique_passwords(text_filename, len(users))
        print("Сгенерированные пароли и строки:", passwords_with_sentences)

        # Создаем уникальное имя файла с временем генерации
        current_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")  # Формат: Год-Месяц-День_Час-Минута-Секунда
        output_filename = f"users_passwords_{current_time}.csv"

        # Сохраняем имена пользователей, пароли и исходные строки в CSV-файл
        save_users_and_passwords_to_csv(users, passwords_with_sentences, output_filename)
        print(f"Имена пользователей, пароли и исходные строки сохранены в файл {output_filename}")

    except FileNotFoundError as e:
        print(e)
    except ValueError as e:
        print(e)

if __name__ == "__main__":
    main()