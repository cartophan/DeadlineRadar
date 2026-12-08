"""Юнит-тесты для бизнес-логики задач."""
import pytest
from datetime import date, timedelta
from unittest.mock import patch, MagicMock
from services import task_service


@patch("services.task_service.task_repo")
def test_add_task_success(mock_repo):
    """Успешное добавление задачи."""
    mock_repo.create_task.return_value = 1

    task_id = task_service.add_task(
        subject="Математика",
        title="Курсовая",
        deadline=date.today() + timedelta(days=7),
        estimated_hours=20.0,
        priority="high"
    )

    assert task_id == 1
    mock_repo.create_task.assert_called_once()


@patch("services.task_service.task_repo")
def test_add_task_invalid_deadline(mock_repo):
    """Ошибка: дедлайн в прошлом."""
    with pytest.raises(ValueError, match="Дедлайн не может быть в прошлом"):
        task_service.add_task(
            subject="Математика",
            title="Курсовая",
            deadline=date.today() - timedelta(days=1),
            estimated_hours=20.0,
            priority="high"
        )


@patch("services.task_service.task_repo")
def test_add_task_invalid_hours(mock_repo):
    """Ошибка: часы <= 0."""
    with pytest.raises(ValueError, match="Часы должны быть > 0"):
        task_service.add_task(
            subject="Математика",
            title="Курсовая",
            deadline=date.today() + timedelta(days=7),
            estimated_hours=0.0,
            priority="high"
        )


@patch("services.task_service.task_repo")
def test_complete_task(mock_repo):
    """Отметка задачи как выполненной."""
    task_service.complete_task(1)
    mock_repo.archive_task.assert_called_once_with(1)
