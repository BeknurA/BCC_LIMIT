# src/visualizer.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def generate_client_spending_report(client_id: str, client_transactions: pd.DataFrame, output_dir: Path):
    """Создает и сохраняет график трат клиента по категориям."""
    if client_transactions.empty:
        return

    # Готовим данные
    spend_by_cat = client_transactions.groupby('category')['amount'].sum().sort_values(ascending=False).head(10)

    # Создаем график
    plt.figure(figsize=(12, 8))
    sns.set_theme(style="whitegrid")
    ax = sns.barplot(x=spend_by_cat.index, y=spend_by_cat.values, hue=spend_by_cat.index, palette="viridis", legend=False)

    ax.set_title(f'Топ-10 категорий трат для клиента {client_id}', fontsize=16)
    ax.set_xlabel('Категория', fontsize=12)
    ax.set_ylabel('Сумма (KZT)', fontsize=12)
    plt.xticks(rotation=45, ha='right')

    # Сохраняем файл
    output_path = output_dir / f'{client_id}_spending_report.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()  # Закрываем, чтобы не отображать в окне


def run_visualization(transactions_df: pd.DataFrame, output_dir: Path, num_reports: int = 5):
    """Запускает генерацию отчетов для нескольких клиентов."""
    print(f"📊 Этап 2.5: Генерация {num_reports} визуальных отчетов...")

    output_dir.mkdir(exist_ok=True)

    # Выбираем случайных клиентов для отчета
    client_ids = transactions_df['client_code'].unique()
    sample_client_ids = pd.Series(client_ids).sample(min(num_reports, len(client_ids)))

    for client_id in sample_client_ids:
        client_transactions = transactions_df[transactions_df['client_code'] == client_id]
        generate_client_spending_report(client_id, client_transactions, output_dir)

    print(f"✅ Отчеты сохранены в папку: {output_dir}")