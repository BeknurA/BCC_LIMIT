# src/benefit_scorer.py
import pandas as pd
import numpy as np
from .config import PRODUCTS


def score_products(features_df: pd.DataFrame) -> pd.DataFrame:
    """
    Вычисляет 'балл полезности' для каждого продукта для каждого клиента.

    Args:
        features_df: DataFrame с обогащенными признаками клиентов.

    Returns:
        DataFrame с баллами по продуктам для каждого клиента.
    """
    print("⚖️  Этап 3: Оценка выгоды продуктов...")

    scores = pd.DataFrame(index=features_df['client_code'])

    # --- Логика оценки для каждого продукта ---

    # 1. Карта Путешественника Ultra
    # Приоритет: доля трат на путешествия и общая сумма трат
    scores['travel_card'] = (
            features_df['travel_spend_share'] * 0.7 +
            np.log1p(features_df['total_spend']) / np.log1p(features_df['total_spend'].max()) * 0.3
    )

    # 2. Кэшбэк-карта
    # Приоритет: доля трат на ежедневные нужды и количество транзакций
    scores['cashback_card'] = (
            features_df['daily_spend_share'] * 0.6 +
            features_df['transaction_count'] / features_df['transaction_count'].max() * 0.4
    )

    # 3. Статус 'Премиум'
    # Приоритет: высокий баланс и наличие валютных операций или больших переводов
    # (для примера, просто используем баланс и общий доход)
    scores['premium_status'] = (
            features_df['avg_monthly_balance_KZT'] / features_df['avg_monthly_balance_KZT'].max() * 0.8 +
            (features_df['status'] == 'Премиальный клиент') * 0.2  # Доп. балл для текущих премиумов
    )

    # ### НОВЫЙ, ИСПРАВЛЕННЫЙ КОД ###

    # 4. Инвестиционный счет
    # Приоритет: положительный денежный поток (net_flow) и высокий доход

    # Сначала вычисляем максимальные значения
    max_positive_net_flow = np.clip(features_df['net_flow'], 0, None).max()
    max_income = features_df['monthly_income_est'].max()

    # Затем создаем "безопасные" знаменатели. Если максимум равен 0, используем 1.
    net_flow_denominator = max_positive_net_flow if max_positive_net_flow > 0 else 1.0
    income_denominator = max_income if max_income > 0 else 1.0

    scores['investment_account'] = (
            (np.clip(features_df['net_flow'], 0, None) / net_flow_denominator * 0.6) +
            (features_df['monthly_income_est'] / income_denominator * 0.4)
    )

    # 5. Карта 'Студент+'
    # Приоритет: статус "Студент" и траты на онлайн-развлечения
    scores['student_card'] = (
            (features_df['status'] == 'Студент') * 0.7 +
            features_df['online_spend_share'] * 0.3
    )

    scores = scores.fillna(0)
    print("✅ Оценка выгоды завершена.")
    return scores


def select_best_product(scores: pd.DataFrame) -> pd.DataFrame:
    """
    Выбирает лучший продукт для каждого клиента на основе максимального балла.
    """
    print("🏆 Этап 4: Выбор наилучшего продукта...")
    best_products = scores.idxmax(axis=1).reset_index()
    best_products.columns = ['client_code', 'product']
    print("✅ Лучшие продукты выбраны.")
    return best_products