"""Подключение к базе данных SQLite и инициализация."""
import sqlite3
import logging
from pathlib import Path
from typing import Optional

# Настройка логирования
logger = logging.getLogger(__name__)

# Путь к БД
DB_PATH = Path("data/deadlineradar.db")


def get_connection() -> sqlite3.Connection:
    """Получить подключение к SQLite.

    Returns:
        sqlite3.Connection объект

    Raises:
        sqlite3.Error: если не удалось подключиться
    """
    try:
        # Создаём директорию data, если её нет
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row  # Доступ к колонкам по имени
        conn.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging
        conn.execute("PRAGMA foreign_keys=ON")
        logger.info(f"Подключение к БД: {DB_PATH}")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Ошибка подключения к БД: {e}")
        raise


def init_db() -> None:
    """Инициализировать базу данных: создать таблицы и дефолтные настройки.

    Создаёт таблицы tasks, settings, completed_tasks если их нет.
    Добавляет дефолтные настройки если таблица settings пуста.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # Таблица настроек
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hours_per_day REAL NOT NULL DEFAULT 6.0 
                    CHECK (hours_per_day > 0 AND hours_per_day <= 24),
                weekend_days TEXT NOT NULL DEFAULT 'Sat,Sun',
                risk_threshold REAL NOT NULL DEFAULT 0.7,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица задач
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                deadline DATE NOT NULL,
                estimated_hours REAL NOT NULL CHECK (estimated_hours > 0),
                priority TEXT NOT NULL CHECK (priority IN ('low','medium','high')),
                status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','done')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_deadline ON tasks(deadline)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)")

        # Таблица архива
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS completed_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_task_id INTEGER,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                deadline DATE NOT NULL,
                estimated_hours REAL NOT NULL,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Дефолтные настройки
        cursor.execute("SELECT COUNT(*) FROM settings")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO settings (hours_per_day, weekend_days, risk_threshold)
                VALUES (6.0, 'Sat,Sun', 0.7)
            """)
            logger.info("Созданы дефолтные настройки")

        conn.commit()
        logger.info("База данных инициализирована")
    except sqlite3.Error as e:
        logger.error(f"Ошибка инициализации БД: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
