import re

# 1. Дата в формате дд.мм.гг или дд.мм.гггг
pattern_date = r"\b\d{2}\.\d{2}\.\d{2,4}\b"

# 2. Время в формате чч.мм или чч:мм
pattern_time = r"\b\d{2}[:.]\d{2}\b"

# 3. Целое число (со знаком и без)
pattern_int = r"[+-]?\d+"

# 4. Вещественное число 
pattern_float = r"[+-]?(\d+\.?\d*|\.\d+)"

# Проверка 1
print("1. Дата (12.05.2026):", bool(re.fullmatch(pattern_date, "12.05.2026")))
print("2. Время (14:30):", bool(re.fullmatch(pattern_time, "14:30")))
print("3. Целое (-42):", bool(re.fullmatch(pattern_int, "-42")))
print("4. Вещественное (.75):", bool(re.fullmatch(pattern_float, ".75")))
print("4. Вещественное (+5.):", bool(re.fullmatch(pattern_float, "+5.")))



test_text = (
    "В тексте есть числа 123, текст456текст, 0, -5. "
    "Слова капсом: ПРИВЕТ, аааБББввв, HTML, Я. "
    "Слова с русской буквой и цифрой: тест1, к2омп, слово99, word1. "
    "Слова с большой буквы: Москва, Python, код, яблоко, Ёж. "
    "Слова на гласную: арбуз, Озеро, apple, Umbrella, стол."
)

# 1. Все натуральные числа
natural_numbers = re.findall(r"[1-9]\d*", test_text)

# 2. Все слова, написанные капсом
caps_words = re.findall(r"[А-ЯЁA-Z]+", test_text)

# 3. Слова, в которых есть русская буква
rus_then_digit = re.findall(r"\b\w*[а-яА-ЯёЁ]\w*\d\w*\b", test_text)

# 4. Все слова, начинающиеся с русской или латинской большой буквы
capitalized_words = re.findall(r"\b[А-ЯЁA-Z]\w*", test_text)

# 5. Слова, которые начинаются на гласную (\b — граница слова)
vowel_words = re.findall(r"\b[аеёиоуыэюяaeiouy]\w*", test_text, flags=re.IGNORECASE)

print("1. Натуральные числа:", natural_numbers)
print("2. Капс:", caps_words)
print("3. Русская буква, затем цифра:", rus_then_digit)
print("4. С заглавной буквы:", capitalized_words)
print("5. На гласную:", vowel_words)