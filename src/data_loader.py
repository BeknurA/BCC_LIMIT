# src/data_loader.py
import pandas as pd
from pathlib import Path
from tqdm import tqdm
from typing import List, Tuple


def load_and_merge_data(data_path: Path, clients_file: Path, num_clients: int) -> Tuple[
    pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Загружает все CSV-файлы, объединяет их и выполняет базовую предобработку.

    Args:
        data_path: Путь к папке с данными.
        clients_file: Путь к файлу с информацией о клиентах.
        num_clients: Количество клиентов для обработки.

    Returns:
        Кортеж из трех DataFrame: клиенты, все транзакции, все переводы.
    """
    print("🚀 Этап 1: Загрузка и объединение данных...")

    try:
        clients_df = pd.read_csv(clients_file)
    except FileNotFoundError:
        print(f"Ошибка: Файл {clients_file} не найден.")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    all_transactions: List[pd.DataFrame] = []
    all_transfers: List[pd.DataFrame] = []

    for i in tqdm(range(1, num_clients + 1), desc="Чтение файлов клиентов"):
        client_code = f"client_{i}"

        # Загрузка транзакций
        trans_path = data_path / f"{client_code}_transactions_3m.csv"
        if trans_path.exists():
            temp_trans_df = pd.read_csv(trans_path)
            all_transactions.append(temp_trans_df)

        # Загрузка переводов
        transfer_path = data_path / f"{client_code}_transfers_3m.csv"
        if transfer_path.exists():
            temp_transfer_df = pd.read_csv(transfer_path)
            all_transfers.append(temp_transfer_df)

    if not all_transactions or not all_transfers:
        print("Ошибка: Не найдены файлы транзакций или переводов.")
        return clients_df, pd.DataFrame(), pd.DataFrame()

    transactions_df = pd.concat(all_transactions, ignore_index=True)
    transfers_df = pd.concat(all_transfers, ignore_index=True)

    # --- Базовая предобработка ---
    transactions_df['date'] = pd.to_datetime(transactions_df['date'])
    transfers_df['date'] = pd.to_datetime(transfers_df['date'])

    print(
        f"✅ Данные успешно загружены: {len(clients_df)} клиентов, {len(transactions_df)} транзакций, {len(transfers_df)} переводов.")

    return clients_df, transactions_df, transfers_df