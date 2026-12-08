"""Нагрузочное тестирование: 1000 задач."""
import time
import random
from datetime import date, timedelta
from repositories.db import init_db, get_connection
from repositories import task_repo
from services import task_service


def run_load_test(n_tasks: int = 1000):
    """Создать N задач и измерить время операций."""
    init_db()

    # 1. Время вставки
    start = time.time()
    for i in range(n_tasks):
        task_repo.create_task(
            subject=f"Subject_{i % 10}",
            title=f"Task_{i}",
            deadline=(date.today() + timedelta(days=random.randint(1, 30))).isoformat(),
            estimated_hours=random.uniform(1, 30),
            priority=random.choice(["low", "medium", "high"])
        )
    insert_time = time.time() - start
    print(f"✅ Вставка {n_tasks} задач: {insert_time:.2f} сек")

    # 2. Время чтения
    start = time.time()
    tasks = task_repo.get_all_tasks()
    read_time = time.time() - start
    print(f"✅ Чтение {len(tasks)} задач: {read_time:.2f} сек")

    # 3. Время расчёта риска для всех
    start = time.time()
    result = task_service.get_active_tasks_with_risk()
    calc_time = time.time() - start
    print(f"✅ Расчёт риска для {len(result)} задач: {calc_time:.2f} сек")

    # Проверка NFR: отклик < 1 сек
    assert read_time < 1.0, f"Чтение слишком медленное: {read_time:.2f}с"
    assert calc_time < 1.0, f"Расчёт слишком медленный: {calc_time:.2f}с"
    print("🎉 Нагрузочный тест пройден!")


if __name__ == "__main__":
    run_load_test(1000)
