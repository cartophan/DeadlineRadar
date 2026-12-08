"""Алгоритм расчёта риск-скора для задач."""
from datetime import date, timedelta
from models.schemas import Task, Settings
import logging

logger = logging.getLogger(__name__)


def count_working_days(start_date: date, end_date: date, weekend_days: str) -> int:
    """Подсчитать рабочие дни между двумя датами.

    Args:
        start_date: Начальная дата
        end_date: Конечная дата
        weekend_days: Выходные дни (CSV: "Sat,Sun")

    Returns:
        Количество рабочих дней

    Examples:
        >>> count_working_days(date(2026, 12, 8), date(2026, 12, 10), "Sat,Sun")
        3
    """
    weekend_set = {d.strip() for d in weekend_days.split(",")}
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    working_days = 0
    current = start_date
    while current <= end_date:
        day_name = day_names[current.weekday()]
        if day_name not in weekend_set:
            working_days += 1
        current += timedelta(days=1)

    return working_days


def calculate_risk(task: Task, settings: Settings) -> tuple[float, str]:
    """Рассчитать риск-скор для задачи.

    Алгоритм:
    1. Подсчитать рабочие дни до дедлайна
    2. Умножить на часы в день → доступные часы
    3. Умножить часы задачи на коэффициент приоритета
    4. Рассчитать raw_risk = (needed - available) / needed
    5. Преобразовать в score (0-100)
    6. Определить статус: 🟢 (<30), 🟡 (30-70), 🔴 (>=70)

    Args:
        task: Объект задачи
        settings: Объект настроек

    Returns:
        Кортеж (risk_score, status_emoji)

    Examples:
        >>> task = Task(id=1, subject="Математика", title="Курсовая",
        ...             deadline=date(2026, 12, 10), estimated_hours=20, priority="high")
        >>> settings = Settings(id=1, hours_per_day=6, weekend_days="Sat,Sun", risk_threshold=0.7)
        >>> calculate_risk(task, settings)
        (50.0, "🟡")
    """
    today = date.today()

    # Если дедлайн уже прошёл
    if task.deadline < today:
        logger.warning(f"Дедлайн задачи {task.id} прошёл")
        return 100.0, "🔴"

    # Подсчёт рабочих дней
    available_days = count_working_days(today, task.deadline, settings.weekend_days)
    available_hours = available_days * settings.hours_per_day

    # Коэффициент приоритета
    priority_coeff = {"high": 1.2, "medium": 1.0, "low": 0.9}.get(task.priority, 1.0)
    needed_hours = task.estimated_hours * priority_coeff

    # Если времени достаточно
    if available_hours >= needed_hours:
        return 0.0, "🟢"

    # Расчёт риска
    raw_risk = (needed_hours - available_hours) / needed_hours
    risk_score = min(max(raw_risk * 100, 0), 100)

    # Определение статуса
    if risk_score < 30:
        status = "🟢"
    elif risk_score < 70:
        status = "🟡"
    else:
        status = "🔴"

    logger.info(f"Риск задачи {task.id}: score={risk_score:.1f}, status={status}")
    return risk_score, status
