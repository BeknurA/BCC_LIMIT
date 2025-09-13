# src/notification_generator.py
import pandas as pd
from .config import PUSH_TEMPLATES, get_random_template


def get_top_spend_category(client_data: pd.Series) -> str:
    """Находит самую затратную категорию клиента из 'ежедневных'."""
    daily_cats = {
        'spend_Продукты питания': 'Продукты питания',
        'spend_Кафе и рестораны': 'Кафе и рестораны',
        'spend_Одежда и обувь': 'Одежда и обувь',
        'spend_Развлечения': 'Развлечения',
        'spend_Косметика и Парфюмерия': 'Косметика',
    }

    top_category = "покупки"  # Значение по умолчанию
    max_spend = 0

    for col, name in daily_cats.items():
        if col in client_data and client_data[col] > max_spend:
            max_spend = client_data[col]
            top_category = name

    return top_category


def generate_push_notification_rule_based(client_data: pd.Series, product_id: str) -> str:
    """
    Собирает персонализированное уведомление из компонентных шаблонов.

    Args:
        client_data: Серия данных по одному клиенту.
        product_id: Идентификатор рекомендованного продукта.

    Returns:
        Собранный текст уведомления.
    """
    try:
        # --- 1. Выбор Приветствия ---
        client_name = client_data['name'].split()[0]
        client_status = client_data['status']
        greeting_templates = PUSH_TEMPLATES['greetings'].get(client_status, PUSH_TEMPLATES['greetings']['default'])
        greeting = get_random_template(greeting_templates).format(name=client_name)

        # --- 2. Выбор "Крючка" и Выгоды ---
        product_templates = PUSH_TEMPLATES['products'][product_id]
        hook = get_random_template(product_templates['hooks'])
        benefit = get_random_template(product_templates['benefits'])

        # *Особая логика для динамических шаблонов*
        if product_id == 'cashback_card':
            top_category = get_top_spend_category(client_data)
            hook = hook.format(top_category=top_category.lower())  # "продукты питания"

        # --- 3. Выбор Призыва к действию ---
        cta = get_random_template(PUSH_TEMPLATES['ctas'])

        # --- 4. Сборка финального уведомления ---
        # Мы заботимся о правильных пробелах и знаках препинания
        final_text = f"{greeting} {hook} {benefit} {cta}"

        # Ограничим длину для реалистичности пуш-уведомления
        return final_text[:220]  # Обычный лимит для пушей

    except KeyError as e:
        print(f"Ошибка: не найден ключ '{e}' в шаблонах для продукта '{product_id}'.")
        # Возвращаем максимально общее уведомление в случае ошибки
        return f"Здравствуйте, {client_data['name']}! У нас есть специальное предложение для вас. Узнайте больше в приложении."
    except Exception as e:
        print(f"Неизвестная ошибка при генерации уведомления: {e}")
        return f"Здравствуйте, {client_data['name']}! Проверьте наши новые предложения в приложении."