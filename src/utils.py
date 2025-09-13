# src/utils.py
import math


def format_kzt(amount: float) -> str:
    """
    Форматирует число в денежный формат KZT согласно редполитике.
    Пример: 12345.67 -> "12 345 ₸"

    """
    # Округляем до целого, так как в примерах нет дробной части
    rounded_amount = math.ceil(amount)
    # Форматируем с пробелом в качестве разделителя разрядов
    formatted_number = f"{rounded_amount:,}".replace(",", " ")
    return f"{formatted_number} ₸"