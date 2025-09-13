# src/feature_engineer.py
import pandas as pd


def create_features(clients_df: pd.DataFrame, transactions_df: pd.DataFrame,
                    transfers_df: pd.DataFrame) -> pd.DataFrame:
    """
    Создает инженерные признаки на основе данных о клиентах.

    Args:
        clients_df: DataFrame с профилями клиентов.
        transactions_df: DataFrame с транзакциями.
        transfers_df: DataFrame с переводами.

    Returns:
        DataFrame с обогащенными данными по каждому клиенту.
    """
    print("🧠 Этап 2: Генерация признаков (Feature Engineering)...")

    if transactions_df.empty or transfers_df.empty:
        print("Предупреждение: DataFrame'ы транзакций или переводов пусты. Генерация признаков невозможна.")
        return clients_df

    # --- Агрегация транзакций ---
    # Группируем по категориям и считаем сумму трат
    category_spends = transactions_df.pivot_table(
        index='client_code',
        columns='category',
        values='amount',
        aggfunc='sum'
    ).fillna(0)
    # Добавляем префикс для ясности
    category_spends = category_spends.add_prefix('spend_')

    # Общие агрегаты по транзакциям
    transactions_agg = transactions_df.groupby('client_code')['amount'].agg(['sum', 'mean', 'count']).rename(columns={
        'sum': 'total_spend',
        'mean': 'avg_transaction_amount',
        'count': 'transaction_count'
    })

    # --- Агрегация переводов ---
    # Суммы пополнений и списаний
    transfers_agg = transfers_df.groupby(['client_code', 'direction'])['amount'].sum().unstack(fill_value=0)
    transfers_agg.columns = ['total_in', 'total_out']
    transfers_agg['net_flow'] = transfers_agg['total_in'] - transfers_agg['total_out']

    # Доход (зарплата + стипендия)
    income_types = ['salary_in', 'stipend_in']
    income_df = transfers_df[transfers_df['type'].isin(income_types)].groupby('client_code')['amount'].sum().rename(
        'monthly_income_est')

    # --- Объединение всех признаков ---
    # Начинаем с исходного client_df и добавляем к нему новые признаки
    enriched_df = clients_df.set_index('client_code')

    # Список всех сгенерированных DataFrame'ов для объединения
    feature_dfs = [category_spends, transactions_agg, transfers_agg, income_df]

    for feature_df in feature_dfs:
        enriched_df = enriched_df.join(feature_df, how='left')

    # Заполняем пропуски нулями, так как отсутствие данных означает отсутствие трат/переводов
    enriched_df = enriched_df.fillna(0)

    # Создаем сложные признаки (отношения)
    # Важно: добавляем маленькое число (epsilon) для избежания деления на ноль
    epsilon = 1e-6
    enriched_df['spend_to_income_ratio'] = enriched_df['total_spend'] / (enriched_df['monthly_income_est'] + epsilon)

    # Доля трат на ключевые группы категорий
    # ### НОВЫЙ, УСТОЙЧИВЫЙ КОД ###

    # Доля трат на ключевые группы категорий
    travel_cats = ['spend_Такси', 'spend_Отели', 'spend_Путешествия', 'spend_АЗС']
    daily_cats = ['spend_Продукты питания', 'spend_Кафе и рестораны', 'spend_Одежда и обувь']
    online_cats = ['spend_Кино', 'spend_Книги', 'spend_Смотрим дома', 'spend_Играем дома']

    # Находим, какие из желаемых колонок реально существуют в DataFrame
    existing_travel_cats = [col for col in travel_cats if col in enriched_df.columns]
    existing_daily_cats = [col for col in daily_cats if col in enriched_df.columns]
    existing_online_cats = [col for col in online_cats if col in enriched_df.columns]

    # Суммируем только по существующим колонкам, избегая ошибки
    enriched_df['travel_spend_share'] = enriched_df[existing_travel_cats].sum(axis=1) / (
                enriched_df['total_spend'] + epsilon)
    enriched_df['daily_spend_share'] = enriched_df[existing_daily_cats].sum(axis=1) / (
                enriched_df['total_spend'] + epsilon)
    enriched_df['online_spend_share'] = enriched_df[existing_online_cats].sum(axis=1) / (
                enriched_df['total_spend'] + epsilon)

    print("✅ Признаки успешно сгенерированы.")
    return enriched_df.reset_index()