# src/pipeline.py
import pandas as pd
from . import config
from .data_loader import load_and_merge_data
from .feature_engineer import create_features
# --- ИЗМЕНЕН ИМПОРТ ---
from .recommendation_engine import calculate_recommendation_scores, select_best_product, calculate_pure_benefits
from .notification_generator import generate_push_notification
from .visualizer import run_visualization


def run_pipeline():
    # Шаг 1: Загрузка
    clients_df, transactions_df, transfers_df = load_and_merge_data(
        config.DATA_PATH, config.CLIENTS_FILE, config.NUM_CLIENTS
    )
    if clients_df.empty:
        print("Не удалось загрузить данные. Завершение работы.")
        return

    # Шаг 2: Признаки
    features_df = create_features(clients_df, transactions_df, transfers_df)

    # Шаг 2.5: Визуализация
    run_visualization(transactions_df, config.OUTPUT_PATH / "reports")

    # Шаг 3-4: Расчет и выбор
    print("--- Запуск рекомендательного движка ---")
    # Сначала считаем чистую выгоду (она понадобится для уведомлений)
    benefits_df = calculate_pure_benefits(features_df)
    # Затем считаем сложные рекомендательные баллы
    scores_df = calculate_recommendation_scores(features_df)
    best_products_df = select_best_product(scores_df, benefits_df)

    # Шаг 5: Генерация уведомлений
    print("✍️  Этап 5: Генерация уведомлений...")
    final_df = pd.merge(features_df, best_products_df, on='client_code')
    final_df['push_notification'] = final_df.apply(generate_push_notification, axis=1)

    # Шаг 6: Сохранение
    print("💾 Этап 6: Сохранение результатов...")
    final_df['product'] = final_df['product_id'].map(config.PRODUCTS)
    output_df = final_df[['client_code', 'product', 'push_notification']]

    config.OUTPUT_PATH.mkdir(exist_ok=True)
    output_df.to_csv(config.OUTPUT_FILE, index=False, encoding='utf-8-sig')

    print(f"🎉 Готово! Результаты в файле: {config.OUTPUT_FILE}")