"""Repository для работы с настройками."""
import sqlite3
from typing import Optional
from models.schemas import Settings
from repositories.db import get_connection
import logging

logger = logging.getLogger(__name__)


def get_settings() -> Settings:
    """Получить текущие настройки.

    Returns:
        Объект Settings

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, hours_per_day, weekend_days, risk_threshold, created_at
            FROM settings
            LIMIT 1
        """)
        row = cursor.fetchone()

        if not row:
            logger.warning("Настройки не найдены, возвращаем дефолтные")
            return Settings(
                id=None,
                hours_per_day=6.0,
                weekend_days="Sat,Sun",
                risk_threshold=0.7
            )

        from datetime import datetime
        settings = Settings(
            id=row["id"],
            hours_per_day=row["hours_per_day"],
            weekend_days=row["weekend_days"],
            risk_threshold=row["risk_threshold"],
            created_at=datetime.strptime(row["created_at"], "%Y-%m-%d %H:%M:%S") if row["created_at"] else None
        )
        logger.info(f"Получены настройки: {settings.hours_per_day} ч/день")
        return settings
    except sqlite3.Error as e:
        logger.error(f"Ошибка получения настроек: {e}")
        raise
    finally:
        conn.close()


def update_settings(hours_per_day: Optional[float] = None,
                    weekend_days: Optional[str] = None,
                    risk_threshold: Optional[float] = None) -> None:
    """Обновить настройки.

    Args:
        hours_per_day: Часы в день
        weekend_days: Выходные (CSV)
        risk_threshold: Порог риска

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()

        updates = []
        values = []

        if hours_per_day is not None:
            updates.append("hours_per_day = ?")
            values.append(hours_per_day)
        if weekend_days is not None:
            updates.append("weekend_days = ?")
            values.append(weekend_days)
        if risk_threshold is not None:
            updates.append("risk_threshold = ?")
            values.append(risk_threshold)

        if updates:
            values.append(1)  # id = 1 (первая запись)
            cursor.execute(f"""
                UPDATE settings
                SET {', '.join(updates)}
                WHERE id = ?
            """, values)
            conn.commit()
            logger.info(f"Настройки обновлены: {updates}")
    except sqlite3.Error as e:
        logger.error(f"Ошибка обновления настроек: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
