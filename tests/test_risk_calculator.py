"""Юнит-тесты для алгоритма риск-скора."""
import pytest
from datetime import date, timedelta
from models.schemas import Task, Settings
from services.risk_calculator import calculate_risk, count_working_days


def test_count_working_days_no_weekends():
    """Подсчёт рабочих дней без выходных."""
    start = date(2026, 12, 8)  # вторник
    end = date(2026, 12, 10)  # четверг
    result = count_working_days(start, end, "")
    assert result == 3


def test_count_working_days_with_weekends():
    """Подсчёт рабочих дней с выходными."""
    start = date(2026, 12, 8)  # вторник
    end = date(2026, 12, 13)  # воскресенье
    result = count_working_days(start, end, "Sat,Sun")
    assert result == 4  # вт, ср, чт, пт


def test_calculate_risk_green_zone():
    """Задача в зелёной зоне (времени достаточно)."""
    task = Task(
        id=1,
        subject="Математика",
        title="Эссе",
        deadline=date.today() + timedelta(days=7),
        estimated_hours=5.0,
        priority="medium"
    )
    settings = Settings(id=1, hours_per_day=6.0, weekend_days="Sat,Sun", risk_threshold=0.7)

    score, status = calculate_risk(task, settings)
    assert score == 0.0
    assert status == "🟢"


def test_calculate_risk_yellow_zone():
    """Задача в жёлтой зоне (впритык)."""
    task = Task(
        id=2,
        subject="Физика",
        title="Лабораторная",
        deadline=date.today() + timedelta(days=2),
        estimated_hours=20.0,
        priority="high"
    )
    settings = Settings(id=1, hours_per_day=6.0, weekend_days="Sat,Sun", risk_threshold=0.7)

    score, status = calculate_risk(task, settings)
    assert 30 <= score < 70
    assert status == "🟡"


def test_calculate_risk_red_zone():
    """Задача в красной зоне (не успеваем)."""
    task = Task(
        id=3,
        subject="Программирование",
        title="Проект",
        deadline=date.today() + timedelta(days=1),
        estimated_hours=20.0,
        priority="high"
    )
    settings = Settings(id=1, hours_per_day=6.0, weekend_days="Sat,Sun", risk_threshold=0.7)

    score, status = calculate_risk(task, settings)
    assert score >= 70
    assert status == "🔴"


def test_calculate_risk_overdue():
    """Просроченная задача."""
    task = Task(
        id=4,
        subject="Английский",
        title="Экзамен",
        deadline=date.today() - timedelta(days=1),
        estimated_hours=10.0,
        priority="high"
    )
    settings = Settings(id=1, hours_per_day=6.0, weekend_days="Sat,Sun", risk_threshold=0.7)

    score, status = calculate_risk(task, settings)
    assert score == 100.0
    assert status == "🔴"
