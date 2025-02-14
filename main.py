import string
import random
import re
import csv
from pathlib import Path
from datetime import datetime
import unittest

TRANSLIT_DICT = {
    'а': 'f', 'б': ',', 'в': 'd', 'г': 'u', 'д': 'l', 'е': 't', 'ё': '`',
    'ж': ';', 'з': 'p', 'и': 'b', 'й': 'q', 'к': 'r', 'л': 'k', 'м': 'v',
    'н': 'y', 'о': 'j', 'п': 'g', 'р': 'h', 'с': 'c', 'т': 'n', 'у': 'e',
    'ф': 'a', 'х': '[', 'ц': 'w', 'ч': 'x', 'ш': 'i', 'щ': 'o', 'ъ': ']',
    'ы': 's', 'ь': 'm', 'э': "'", 'ю': '.', 'я': 'z'
}

def translit_text(text):
    result = ''.join(TRANSLIT_DICT.get(char.lower(), char) for char in text)
    return result.capitalize() if text and text[0].isupper() else result

def translit_password(password):
    result = []
    for char in password:
        translit_char = translit_text(char.lower())
        result.append(translit_char.upper() if char.isupper() else translit_char)
    return ''.join(result)

def contains_punctuation(text):
    return any(char in string.punctuation for char in text)

def generate_password(word, length=4):
    if not word:
        raise ValueError("Базовое слово не может быть пустым")
    digits = string.digits
    return word + "".join(random.choice(digits) for _ in range(length))

def read_users_from_csv(filename):
    path = Path(filename)
    if not path.exists():
        raise FileNotFoundError(f"Файл {filename} не найден.")
    
    with open(path, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader, None)  # Пропускаем заголовок
        users = [row[0] for row in reader if row]
    
    if not users:
        raise ValueError("Файл пользователей пуст или содержит некорректные данные.")
    
    return users

def choose_word_with_neighbors(filename, context_words=2, max_attempts=100):
    path = Path(filename)
    if not path.exists():
        raise FileNotFoundError(f"Файл {filename} не найден.")
    
    with open(path, "r", encoding="utf-8") as file:
        text = file.read().strip()
        words = [re.sub(r'[^\w\s]+', '', word.lower()) for word in text.split()]
        words = [word for word in words if len(word) >= 2]
        
        if len(words) < (2 * context_words + 1):
            raise ValueError("Недостаточно слов для выбора контекста.")
        
        for _ in range(max_attempts):
            index = random.randint(context_words, len(words) - context_words - 1)
            chosen_words = words[index - context_words : index + context_words + 1]
            if all(len(word) >= 2 for word in chosen_words) and not any(contains_punctuation(translit_text(word)) for word in chosen_words):
                return chosen_words, " ".join(chosen_words)
        raise ValueError("Не удалось выбрать подходящие слова после множества попыток.")

def sum_first_two_chars(words):
    if not words:
        raise ValueError("Список слов не может быть пустым")
    return "".join((word[:2].capitalize() if len(word) >= 2 else word.capitalize()) for word in words)

def generate_unique_passwords(filename, users, context_words=2):
    unique_passwords = set()
    results = []
    
    attempts = 0
    while len(unique_passwords) < users:
        if attempts > users * 10:
            raise ValueError("Слишком много неудачных попыток генерации уникальных паролей.")
        try:
            chosen_words, full_sentence = choose_word_with_neighbors(filename, context_words)
            rupass = sum_first_two_chars(chosen_words)
            if rupass not in unique_passwords:
                unique_passwords.add(rupass)
                password = generate_password(rupass)
                results.append((password, full_sentence))
        except (FileNotFoundError, ValueError):
            attempts += 1
    
    return results

def save_users_and_passwords_to_csv(users, passwords_with_sentences, output_filename):
    path = Path(output_filename)
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Username", "Password", "Source Sentence", "Translit Password"])
        for user, (password, sentence) in zip(users, passwords_with_sentences):
            translit_pass = translit_password(password)
            writer.writerow([user, password, sentence, translit_pass])

def main():
    user_file = "users.csv"
    text_file = "pushkin.txt"
    
    try:
        users = read_users_from_csv(user_file)
        passwords_with_sentences = generate_unique_passwords(text_file, len(users))
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        output_file = f"generated_passwords_{timestamp}.csv"
        
        save_users_and_passwords_to_csv(users, passwords_with_sentences, output_file)
        print(f"Пароли успешно сохранены в {output_file}")
    
    except (FileNotFoundError, ValueError) as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    main()
