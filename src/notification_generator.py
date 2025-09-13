# src/notification_generator.py
import pandas as pd
from .config import PUSH_TEMPLATES, PRODUCTS, BENEFIT_PARAMS
from .utils import format_kzt


def _get_relevant_context(row: pd.Series, product_id: str) -> str:
    """
    Находит лучший 'крючок' для персонализации в зависимости от продукта.
    Это мозг нашего генератора. (УСТОЙЧИВАЯ ВЕРСИЯ)
    """
    # Для КАРТЫ ПУТЕШЕСТВЕННИКА
    if product_id == 'travel_card':
        travel_cats = {f"spend_{cat}": cat.lower() for cat in BENEFIT_PARAMS['travel_card']['categories']}
        # Находим, какие из желаемых колонок реально существуют в данных клиента
        existing_cats = [cat for cat in travel_cats.keys() if cat in row.index]
        if existing_cats: # Если есть хотя бы одна из категорий
            top_travel_spend = row[existing_cats].astype(float).nlargest(1)
            if not top_travel_spend.empty and top_travel_spend.iloc[0] > 0:
                return travel_cats[top_travel_spend.index[0]]

    # Для ПРЕМИАЛЬНОЙ КАРТЫ
    elif product_id == 'premium_card':
        premium_cats = {f"spend_{cat}": cat.lower() for cat in BENEFIT_PARAMS['premium_card']['premium_categories']}
        # Находим, какие из желаемых колонок реально существуют в данных клиента
        existing_cats = [cat for cat in premium_cats.keys() if cat in row.index]
        if existing_cats: # Если есть хотя бы одна из категорий
            top_premium_spend = row[existing_cats].astype(float).nlargest(1)
            if not top_premium_spend.empty and top_premium_spend.iloc[0] > 5000:
                return f"стиль жизни и траты в категории «{premium_cats[top_premium_spend.index[0]]}»"
        # Если релевантных трат нет, но баланс высокий, ссылаемся на него
        if row.get('avg_monthly_balance_KZT', 0) > 500000:
            return "высокий остаток на счете"

    # Для КРЕДИТНОЙ КАРТЫ
    elif product_id == 'credit_card':
        currency_cols = ['spend_KZT', 'spend_USD', 'spend_EUR']
        spend_cols = [col for col in row.index if col.startswith('spend_') and col not in currency_cols]
        if spend_cols:
            top_category = row[spend_cols].astype(float).nlargest(1).index[0].replace('spend_', '')
            return top_category.lower()

    # Для ИНВЕСТИЦИЙ
    elif product_id == 'investment_account':
        if row.get('avg_monthly_balance_KZT', 0) > 150000:
             return "у вас есть свободные средства для роста"

    # Если ничего не нашли, возвращаем общий контекст
    return "стиль ваших финансов"

def generate_push_notification(row: pd.Series) -> str:
    """Генерирует финальное, гипер-персонализированное уведомление."""
    product_id = row['product_id']
    product_name = PRODUCTS.get(product_id, "наш новый продукт")
    template = PUSH_TEMPLATES.get(product_id)

    # Если для продукта нет шаблона, используем запасной
    if not template:
        return PUSH_TEMPLATES['fallback'].format(
            name=row['name'].split()[0],
            product_name=product_name
        )

    # --- Основная логика: собираем параметры для шаблона ---
    params = {
        "name": row['name'].split()[0],
        "benefit": format_kzt(row.get('benefit_kzt', 0)),
        "context": _get_relevant_context(row, product_id)
    }

    # Добавляем специфичные для продукта параметры, если они нужны в шаблоне
    if product_id == 'premium_card':
        params["cashback_rate"] = f"{BENEFIT_PARAMS['premium_card']['premium_cashback_rate']:.0%}"

    try:
        # Заполняем шаблон собранными параметрами
        return template.format(**params)
    except KeyError as e:
        # Если вдруг в шаблоне есть параметр, который мы не смогли вычислить,
        # используем запасной вариант, чтобы избежать ошибки.
        print(f"ПРЕДУПРЕЖДЕНИЕ: Для шаблона '{product_id}' не найден параметр {e}. Использован fallback.")
        return PUSH_TEMPLATES['fallback'].format(
            name=params["name"],
            product_name=product_name
        )