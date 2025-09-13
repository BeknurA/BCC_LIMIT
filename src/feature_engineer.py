# src/feature_engineer.py
import pandas as pd


def create_features(clients_df: pd.DataFrame, transactions_df: pd.DataFrame,
                    transfers_df: pd.DataFrame) -> pd.DataFrame:
    print("🧠 Этап 2: Генерация признаков (Feature Engineering)...")

    # --- Агрегация транзакций ---
    # Сумма трат по каждой категории
    category_spends = transactions_df.pivot_table(
        index='client_code', columns='category', values='amount', aggfunc='sum'
    ).fillna(0).add_prefix('spend_')

    # Количество транзакций по каждой категории
    category_counts = transactions_df.pivot_table(
        index='client_code', columns='category', values='amount', aggfunc='count'
    ).fillna(0).add_prefix('count_')

    # Траты по валютам
    currency_spends = transactions_df.pivot_table(
        index='client_code', columns='currency', values='amount', aggfunc='sum'
    ).fillna(0).add_prefix('spend_')

    # Общие агрегаты
    transactions_agg = transactions_df.groupby('client_code')['amount'].agg(
        ['sum', 'mean', 'count', 'std']
    ).rename(columns={
        'sum': 'total_spend', 'mean': 'avg_transaction', 'count': 'transaction_count', 'std': 'spend_volatility'
    }).fillna(0)

    # --- Агрегация переводов ---
    transfers_agg = transfers_df.groupby('client_code')['amount'].agg(['sum', 'count']).rename(columns={
        'sum': 'total_transfers_volume', 'count': 'transfers_count'
    })

    # Количество и объемы по типам переводов (in/out)
    transfer_types_agg = transfers_df.pivot_table(
        index='client_code', columns='type', values='amount', aggfunc='sum'
    ).fillna(0).add_prefix('volume_')

    # --- Объединение всех признаков ---
    enriched_df = clients_df.set_index('client_code')
    feature_dfs = [
        category_spends, category_counts, currency_spends,
        transactions_agg, transfers_agg, transfer_types_agg
    ]
    for feature_df in feature_dfs:
        enriched_df = enriched_df.join(feature_df, how='left')

    # Заполняем пропуски нулями, предполагая, что NaN означает отсутствие активности
    enriched_df = enriched_df.fillna(0)

    print("✅ Признаки успешно сгенерированы.")
    return enriched_df.reset_index()