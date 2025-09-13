# src/main.py

# ### ИЗМЕНЕНО: Используем относительные импорты ###
from .pipeline import run_pipeline
import time

if __name__ == "__main__":
    start_time = time.time()
    print("--- Запуск системы персонализированных рекомендаций ---")

    run_pipeline()

    end_time = time.time()
    print(f"--- Работа завершена за {end_time - start_time:.2f} секунд ---")