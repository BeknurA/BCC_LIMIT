# src/recommendation_engine.py
import pandas as pd
import numpy as np
from .config import BENEFIT_PARAMS, PRODUCT_COSTS, BENEFIT_CAPS, PROFILE_MATCH_WEIGHT


# --- Функции расчета соответствия профилю (Profile Match Score) ---
# Возвращают балл от 0 до 1

def _get_travel_profile_match(row: pd.Series) -> float:
    travel_spend = sum(row.get(f"spend_{cat}", 0) for cat in BENEFIT_PARAMS['travel_card']['categories'])
    total_spend = row.get('total_spend', 0)

    # Защита от деления на ноль
    denominator = total_spend if total_spend > 0 else 1.0
    travel_share = travel_spend / denominator

    return min(1.0, travel_share / 0.15)  # Идеал = 15% бюджета на путешествия


def _get_premium_profile_match(row: pd.Series) -> float:
    balance_score = min(1.0, row.get('avg_monthly_balance_KZT', 0) / 1_000_000)
    premium_spend = sum(row.get(f"spend_{cat}", 0) for cat in BENEFIT_PARAMS['premium_card']['premium_categories'])
    total_spend = row.get('total_spend', 0)

    # Защита от деления на ноль
    denominator = total_spend if total_spend > 0 else 1.0
    spend_score = min(1.0, (premium_spend / denominator) / 0.20)  # Идеал = 20% на премиум

    return (balance_score * 0.6) + (spend_score * 0.4)

# --- Функции расчета выгоды (остаются похожими, но теперь мы их скомбинируем) ---

def _calculate_travel_card_benefit(row: pd.Series) -> float:
    # ... (код расчета выгоды без изменений)
    params = BENEFIT_PARAMS['travel_card']
    total_travel_spend = sum(row.get(f"spend_{cat}", 0) for cat in params['categories'])
    return total_travel_spend * params['cashback_rate']


def _calculate_premium_card_benefit(row: pd.Series) -> float:
    # ... (код расчета выгоды без изменений)
    params = BENEFIT_PARAMS['premium_card']
    base_spend = row.get('total_spend', 0)
    premium_spend = sum(row.get(f"spend_{cat}", 0) for cat in params['premium_categories'])
    base_benefit = (base_spend - premium_spend) * params['base_cashback_rate']
    premium_benefit = premium_spend * params['premium_cashback_rate']
    saved_fees = row.get('volume_atm_withdrawal', 0) / 50000 * params['saved_fee_atm']
    return base_benefit + premium_benefit + saved_fees


def _calculate_credit_card_benefit(row: pd.Series) -> float:
    # ... (код расчета выгоды без изменений)
    params = BENEFIT_PARAMS['credit_card']
    spend_cols = [col for col in row.index if col.startswith('spend_')]
    top_3_spend = row[spend_cols].astype(float).nlargest(3).sum()
    online_spend = sum(row.get(f"spend_{cat}", 0) for cat in params['online_categories'])
    return (top_3_spend + online_spend) * params['cashback_rate']


def calculate_recommendation_scores(features_df: pd.DataFrame) -> pd.DataFrame:
    print("🧠 Этап 3: Работа гибридного рекомендательного движка...")
    scores = features_df[['client_code']].copy()

    # Рассчитываем выгоду, соответствие профилю и итоговый балл для каждого продукта

    # Travel Card
    benefit_travel = features_df.apply(_calculate_travel_card_benefit, axis=1)
    capped_benefit_travel = np.minimum(benefit_travel, BENEFIT_CAPS.get('travel_card', BENEFIT_CAPS['default']))
    match_travel = features_df.apply(_get_travel_profile_match, axis=1)
    scores['travel_card'] = capped_benefit_travel * (match_travel * PROFILE_MATCH_WEIGHT)

    # Premium Card
    benefit_premium = features_df.apply(_calculate_premium_card_benefit, axis=1)
    capped_benefit_premium = np.minimum(benefit_premium, BENEFIT_CAPS.get('premium_card', BENEFIT_CAPS['default']))
    cost_premium = PRODUCT_COSTS.get('premium_card', PRODUCT_COSTS['default'])
    match_premium = features_df.apply(_get_premium_profile_match, axis=1)
    scores['premium_card'] = (capped_benefit_premium - cost_premium) * (match_premium * PROFILE_MATCH_WEIGHT)

    # Credit Card
    benefit_credit = features_df.apply(_calculate_credit_card_benefit, axis=1)
    capped_benefit_credit = np.minimum(benefit_credit, BENEFIT_CAPS.get('credit_card', BENEFIT_CAPS['default']))
    # У кредитки простое соответствие - любой, кто тратит деньги, подходит.
    scores['credit_card'] = capped_benefit_credit  # Не домножаем на профиль, чтобы она не была слишком сильной

    # ... и так далее для других продуктов
    scores = scores.fillna(0)
    scores[scores < 0] = 0  # Убираем отрицательные баллы (если стоимость превысила выгоду)

    print("✅ Расчет рекомендательных баллов завершен.")
    return scores


def select_best_product(scores_df: pd.DataFrame, benefits_df: pd.DataFrame) -> pd.DataFrame:
    print("🏆 Этап 4: Выбор наилучшего продукта...")
    melted_scores = scores_df.melt(id_vars='client_code', var_name='product_id', value_name='score')
    best_products = melted_scores.loc[melted_scores.groupby('client_code')['score'].idxmax()]

    # Добавляем реальную выгоду в KZT для использования в уведомлении
    melted_benefits = benefits_df.melt(id_vars='client_code', var_name='product_id', value_name='benefit_kzt')
    best_products = pd.merge(best_products, melted_benefits, on=['client_code', 'product_id'])

    print("✅ Лучшие продукты выбраны.")
    return best_products


# ### НОВАЯ ФУНКЦИЯ, КОТОРУЮ МОЖНО ВЫЗЫВАТЬ ИЗВНЕ ###
def calculate_pure_benefits(features_df: pd.DataFrame) -> pd.DataFrame:
    """
    Рассчитывает чистую финансовую выгоду в KZT для продуктов,
    где это возможно. Нужна для подстановки в текст уведомлений.
    """
    benefits = features_df[['client_code']].copy()

    # Вызываем "внутренние" функции этого модуля
    benefits['travel_card'] = features_df.apply(_calculate_travel_card_benefit, axis=1)
    benefits['premium_card'] = features_df.apply(_calculate_premium_card_benefit, axis=1)
    benefits['credit_card'] = features_df.apply(_calculate_credit_card_benefit, axis=1)

    return benefits.fillna(0)