"""Бизнес-логика для работы с задачами."""
from datetime import date
from typing import List, Tuple
from models.schemas import Task, Settings
from repositories import task_repo, settings_repo
from services.risk_calculator import calculate_risk
import logging

logger = logging.getLogger(__name__)


def add_task(subject: str, title: str, deadline: date,
             estimated_hours: float, priority: str) -> int:
    """Добавить новую задачу.

    Args:
        subject: Предмет
        title: Название
        deadline: Дедлайн
        estimated_hours: Оценка часов
        priority: Приоритет (low/medium/high)

    Returns:
        ID созданной задачи

    Raises:
        ValueError: если невалидные данные
    """
    if deadline < date.today():
        raise ValueError("Дедлайн не может быть в прошлом")
    if estimated_hours <= 0:
        raise ValueError("Часы должны быть > 0")
    if priority not in ("low", "medium", "high"):
        raise ValueError("Приоритет должен быть low/medium/high")

    task_id = task_repo.create_task(subject, title, deadline, estimated_hours, priority)
    logger.info(f"Добавлена задача ID={task_id}: {title}")
    return task_id


def complete_task(task_id: int) -> None:
    """Отметить задачу как выполненную (архивировать).

    Args:
        task_id: ID задачи

    Raises:
        ValueError: если задача не найдена
    """
    task_repo.archive_task(task_id)
    logger.info(f"Задача ID={task_id} отмечена как выполненная")


def get_active_tasks_with_risk() -> List[Tuple[Task, float, str]]:
    """Получить активные задачи с расчётом риска.

    Returns:
        Список кортежей (Task, risk_score, status_emoji)
    """
    tasks = task_repo.get_all_tasks(status="active")
    settings = settings_repo.get_settings()

    result = []
    for task in tasks:
        risk_score, status = calculate_risk(task, settings)
        result.append((task, risk_score, status))

    # Сортировка по риску (убывание)
    result.sort(key=lambda x: x[1], reverse=True)
    logger.info(f"Получено {len(result)} активных задач с риском")
    return result


def get_daily_metrics() -> dict:
    """Получить метрики для дашборда.

    Returns:
        Словарь с метриками:
        - total_tasks: всего активных задач
        - critical_tasks: задач с 🔴
        - hours_today: часов на сегодня
    """
    tasks_with_risk = get_active_tasks_with_risk()
    settings = settings_repo.get_settings()

    total = len(tasks_with_risk)
    critical = sum(1 for _, _, status in tasks_with_risk if status == "🔴")
    hours_today = sum(task.estimated_hours for task, _, _ in tasks_with_risk)

    return {
        "total_tasks": total,
        "critical_tasks": critical,
        "hours_today": hours_today
    }
