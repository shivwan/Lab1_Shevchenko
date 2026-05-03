from __future__ import annotations

import random


def generate_captcha() -> tuple[str, int]:
    """Создает простую математическую капчу."""
    a = random.randint(2, 9)
    b = random.randint(2, 9)
    operation = random.choice(["+", "-"])
    if operation == "+":
        return f"{a} + {b}", a + b
    if a < b:
        a, b = b, a
    return f"{a} - {b}", a - b


def validate_captcha(user_answer: str | None, correct_answer: int | None) -> bool:
    """Проверяет ответ пользователя на капчу."""
    if correct_answer is None or user_answer is None:
        return False
    try:
        return int(user_answer.strip()) == int(correct_answer)
    except ValueError:
        return False
