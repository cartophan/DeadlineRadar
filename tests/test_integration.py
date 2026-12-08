"""Интеграционные тесты: repository ↔ service ↔ БД."""
import pytest
from datetime import date, timedelta
from repositories.db import init_db, get_connection
from repositories import task_repo, settings_repo
from services import task_service
from services.risk_calculator import calculate_risk


def test_full_task_lifecycle(test_db):
    """Полный жизненный цикл задачи: создание → риск → архив."""
    # Создаём задачу через service
    task_id = task_service.add_task(
        subject="Математика",
        title="Курсовая",
        deadline=date.today() + timedelta(days=5),
        estimated_hours=10.0,
        priority="medium"
    )
    assert task_id > 0

    # Получаем через repository
    tasks = task_repo.get_all_tasks(status="active")
    assert len(tasks) == 1
    assert tasks[0].title == "Курсовая"

    # Считаем риск
    settings = settings_repo.get_settings()
    score, status = calculate_risk(tasks[0], settings)
    assert 0 <= score <= 100
    assert status in ("🟢", "🟡", "🔴")

    # Архивируем
    task_service.complete_task(task_id)

    # Проверяем архив
    active = task_repo.get_all_tasks(status="active")
    completed = task_repo.get_completed_tasks()
    assert len(active) == 0
    assert len(completed) == 1


def test_settings_persistence(test_db):
    """Настройки сохраняются между вызовами."""
    settings_repo.update_settings(hours_per_day=8.0, weekend_days="Sun")
    settings = settings_repo.get_settings()
    assert settings.hours_per_day == 8.0
    assert settings.weekend_days == "Sun"


def test_risk_calculation_with_real_db(test_db):
    """Риск-скор считается корректно с реальными данными из БД."""
    task_repo.create_task(
        subject="Физика",
        title="Лаба",
        deadline=(date.today() + timedelta(days=1)).isoformat(),
        estimated_hours=20.0,
        priority="high"
    )
    tasks = task_repo.get_all_tasks()
    settings = settings_repo.get_settings()
    score, status = calculate_risk(tasks[0], settings)
    assert status == "🔴"  # 20 часов за 1 день при 6ч/день — критично


def test_multiple_tasks_sorting(test_db):
    """Задачи сортируются по риску (убывание)."""
    task_repo.create_task("A", "Зелёная", (date.today() + timedelta(days=30)).isoformat(), 2.0, "low")
    task_repo.create_task("B", "Красная", (date.today() + timedelta(days=1)).isoformat(), 20.0, "high")
    task_repo.create_task("C", "Жёлтая", (date.today() + timedelta(days=3)).isoformat(), 15.0, "medium")

    result = task_service.get_active_tasks_with_risk()
    assert len(result) == 3
    # Первый элемент — самый рискованный
    assert result[0][1] >= result[1][1] >= result[2][1]
