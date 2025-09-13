# src/pipeline.py
import pandas as pd
from tqdm import tqdm
from . import config
from .data_loader import load_and_merge_data
from .feature_engineer import create_features
from .benefit_scorer import score_products, select_best_product
# ### ИЗМЕНЕНО: Импортируем новую функцию ###
from .notification_generator import generate_push_notification_rule_based


# tqdm.pandas() больше не нужен для этой операции, но оставим для возможного будущего

def run_pipeline():
    """
    Запускает полный конвейер от загрузки данных до генерации уведомлений.
    """
    # Шаги 1-4 остаются без изменений
    clients_df, transactions_df, transfers_df = load_and_merge_data(
        config.DATA_PATH, config.CLIENTS_FILE, config.NUM_CLIENTS
    )
    if clients_df.empty:
        print("Не удалось загрузить данные. Завершение работы.")
        return

    features_df = create_features(clients_df, transactions_df, transfers_df)
    scores_df = score_products(features_df)
    best_products_df = select_best_product(scores_df)
    final_df = pd.merge(features_df, best_products_df, on='client_code')

    # ### ИЗМЕНЕНО: Шаг 5 - вызываем новую, локальную функцию генерации ###
    print("✍️  Этап 5: Генерация уведомлений (локальный движок)...")
    # Эта операция теперь очень быстрая, progress_apply не обязателен
    final_df['push_notification'] = final_df.apply(
        lambda row: generate_push_notification_rule_based(row, row['product']), axis=1
    )

    # Шаг 6 остается без изменений
    print("💾 Этап 6: Сохранение результатов...")
    final_df['product_name'] = final_df['product'].map({k: v['name'] for k, v in config.PRODUCTS.items()})
    output_df = final_df[['client_code', 'product_name', 'push_notification']]
    config.OUTPUT_PATH.mkdir(exist_ok=True)
    output_df.to_csv(config.OUTPUT_FILE, index=False, encoding='utf-8-sig')

    print(f"🎉 Готово! Результаты сохранены в файл: {config.OUTPUT_FILE}")
    print("\nПример результата:")
    print(output_df.head())