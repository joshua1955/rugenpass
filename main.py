import string
import random
import re
import csv
import logging
import argparse
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

TRANSLIT_DICT = {...}  # Оставляем без изменений

def translit_text(text):
    result = ''.join(TRANSLIT_DICT.get(char.lower(), char) for char in text)
    return result.capitalize() if text and text[0].isupper() else result

def translit_password(password):
    return ''.join(
        translit_text(char.lower()).upper() if char.isupper() else translit_text(char.lower())
        for char in password
    )

def contains_punctuation(text):
    return any(char in string.punctuation for char in text)

def generate_password(words, total_length):
    if not isinstance(words, list) or not words:
        raise ValueError("Список слов для генерации пароля не может быть пустым")
        base = ''.join(words)
    if len(base) >= total_length:
        return base[:total_length]
    digits_needed = total_length - len(base)
    return base + ''.join(random.choices(string.digits, k=digits_needed))

def read_users_from_csv(filename):
    path = Path(filename)
    if not path.exists():
        logging.warning(f"Файл {filename} не найден. Создаю пустой users.csv, заполните его именами пользователей.")
        with open(path, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Username"])
        return []
    
    
    with open(path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        users = [row['Username'] for row in reader if 'Username' in row and row['Username']]
    
    if not users:
        raise ValueError("Файл пользователей пуст или содержит некорректные данные.")
    
    return users

def choose_word_with_neighbors(filename, context_words=2, max_attempts=100):
    path = Path(filename)
    if not path.exists():
        raise FileNotFoundError(f"Файл {filename} не найден.")
    
    with open(path, "r", encoding="utf-8") as file:
        words = [re.sub(r'[^\w\s]+', '', word.lower()) for word in file.read().split() if len(word) >= 2]
        
    if len(words) < (2 * context_words + 1):
        raise ValueError("Недостаточно слов для выбора контекста.")
    
    for _ in range(max_attempts):
        index = random.randint(context_words, len(words) - context_words - 1)
        chosen_words = words[index - context_words : index + context_words + 1]
        if all(len(word) >= 2 for word in chosen_words) and not any(contains_punctuation(translit_text(word)) for word in chosen_words):
            return chosen_words, " ".join(chosen_words)
    
    raise ValueError("Не удалось выбрать подходящие слова после множества попыток.")

def sum_first_two_chars(words):
    return "".join(word[:2].capitalize() for word in words if len(word) >= 2)

def generate_unique_passwords(filename, users_count, context_words=2, total_length=8):
    unique_passwords = set()
    results = []
    
    attempts = 0
    while len(unique_passwords) < users_count:
        if attempts > users_count * 10:
            raise ValueError("Слишком много неудачных попыток генерации уникальных паролей.")
        try:
            chosen_words, full_sentence = choose_word_with_neighbors(filename, context_words)
            rupass = sum_first_two_chars(chosen_words)
            if rupass not in unique_passwords:
                unique_passwords.add(rupass)
                password = generate_password(chosen_words, total_length)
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
    parser = argparse.ArgumentParser(description="Генерация паролей с заданной длиной на основе текста и списка пользователей.")
    parser.add_argument("--users", type=str, default="users.csv", help="Файл с пользователями")
    parser.add_argument("--text", type=str, default="pushkin.txt", help="Файл с текстом")
    parser.add_argument("--context", type=int, default=2, help="Количество слов для контекста")
    parser.add_argument("--length", type=int, default=4, help="Количество символов в пароле")
    if len(vars(parser.parse_args())) == 0:
        parser.print_help()
        exit(1)
    args = parser.parse_args()
    
    try:
        users = read_users_from_csv(args.users)
        passwords_with_sentences = generate_unique_passwords(args.text, len(users), args.context, args.length)
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        output_file = f"generated_passwords_{timestamp}.csv"
        
        save_users_and_passwords_to_csv(users, passwords_with_sentences, output_file)
        logging.info(f"Пароли успешно сохранены в {output_file}")
    
    except (FileNotFoundError, ValueError) as e:
        logging.error(f"Ошибка: {e}")

if __name__ == "__main__":
    main()
