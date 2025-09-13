# src/config.py
from pathlib import Path

# --- Пути ---
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data"
OUTPUT_PATH = BASE_DIR / "output"
CLIENTS_FILE = DATA_PATH / "clients.csv"
OUTPUT_FILE = OUTPUT_PATH / "recommendations.csv"
NUM_CLIENTS = 60

# --- Наименования продуктов ---
PRODUCTS = {
    "travel_card": "Карта для путешествий",
    "premium_card": "Премиальная карта",
    "credit_card": "Кредитная карта",
    "investment_account": "Инвестиции (брокерский счёт)",
    # Добавьте другие продукты по мере расширения логики
}

# --- Параметры для ГИБРИДНОЙ МОДЕЛИ РЕКОМЕНДАЦИЙ ---
PROFILE_MATCH_WEIGHT = 1.5
PRODUCT_COSTS = {"premium_card": 15000, "default": 0}
BENEFIT_CAPS = {"credit_card": 30000, "travel_card": 40000, "default": float('inf')}
BENEFIT_PARAMS = {
    "travel_card": {"cashback_rate": 0.07, "categories": ["Путешествия", "Такси", "Отели", "АЗС"]},
    "premium_card": {"base_cashback_rate": 0.02, "premium_cashback_rate": 0.05, "premium_categories": ["Ювелирные украшения", "Косметика и Парфюмерия", "Кафе и рестораны"], "saved_fee_atm": 300, "saved_fee_transfer": 200 },
    "credit_card": {"cashback_rate": 0.06, "online_categories": ["Едим дома", "Смотрим дома", "Играем дома"]},
}

# --- ФИНАЛЬНЫЕ ШАБЛОНЫ УВЕДОМЛЕНИЙ ---
PUSH_TEMPLATES = {
    "travel_card": "{name}, видим, вы часто тратите на {context}. С картой для путешествий могли бы вернуть ≈{benefit} за поездки. Открыть карту.",
    "premium_card": "{name}, ваш {context} заслуживает большего. Премиум-карта вернет до {cashback_rate}% кэшбэка и даст особые привилегии. Узнать больше.",
    "credit_card": "{name}, ваша самая частая категория покупок — «{context}». Получайте до 6% кэшбэка с этих трат по кредитной карте. Заказать сейчас.",
    "investment_account": "{name}, {context}. Начните инвестировать от 1 000 ₸ и приумножайте капитал. Открыть счёт.",
    "fallback": "{name}, взгляните на наше специальное предложение по продукту «{product_name}»! Узнайте больше в приложении."
}