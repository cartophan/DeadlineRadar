"""Модели данных для DeadlineRadar."""
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Task:
    """Модель задачи.

    Attributes:
        id: Уникальный идентификатор задачи
        subject: Предмет/категория
        title: Название задачи
        deadline: Дедлайн сдачи
        estimated_hours: Оценка трудозатрат в часах
        priority: Приоритет (low/medium/high)
        status: Статус (active/done)
        created_at: Дата создания
    """
    id: Optional[int]
    subject: str
    title: str
    deadline: date
    estimated_hours: float
    priority: str
    status: str = "active"
    created_at: Optional[datetime] = None


@dataclass
class Settings:
    """Модель настроек пользователя.

    Attributes:
        id: Уникальный идентификатор
        hours_per_day: Доступные часы в день
        weekend_days: Выходные дни (CSV: "Sat,Sun")
        risk_threshold: Порог риска (0.0-1.0)
        created_at: Дата создания
    """
    id: Optional[int]
    hours_per_day: float
    weekend_days: str
    risk_threshold: float
    created_at: Optional[datetime] = None
