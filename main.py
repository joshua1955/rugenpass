import string
import random
import re
import csv

def generate_password(word, length=4):
    # Определяем символы, которые могут быть использованы в пароле
    characters = string.digits
    # Генерируем пароль заданной длины 8 букв + 4 цифры
    password = word + "".join(random.choice(characters) for _ in range(length))
    return password

def choose_random_words(filename, count):
    with open(filename, "r", encoding="utf-8") as file:
        text = file.read().strip()
        words = [re.sub(r'[^\w\s]+', '', word.lower()) for word in text.split()]
        while True:
            start_index = random.randint(0, len(words) - count)
            chosen_words = words[start_index : start_index + count]
            if all(len(word) >=2 for word in chosen_words):
                break
        return chosen_words

def sum_first_two_chars(arr):
    result = []
    for element in arr:
        result.append(element[:2].capitalize())
    return ''.join(result)

def counter(users):
    arr_passwords = {}
    arr_words = set()
    while len(arr_words)!=users:
        result = choose_random_words(filename, 4)
        # print(f"Случайно выбранные 4 слова: {result}")
        rupass = sum_first_two_chars(result)
        # print(f"РуПасс: {rupass}")
        arr_words.add(rupass)
    arr_rupassdig = [generate_password(word) for word in arr_words]
    # rupassdig = generate_password(rupass)
    # print(f"РуПассDig: {rupassdig}")
    # arr_passwords[word for word in arr_rupassdig] = "".join(word+' ' for word in result)
    # arr_passwords[rupassdig] = "".join(word+' ' for word in result)
    print(arr_rupassdig)

filename = "pushkin.txt"
try:
    counter(5)
except FileNotFoundError:
    print(f"Файл источник не найден.")
except ValueError as e:
    print(e)

