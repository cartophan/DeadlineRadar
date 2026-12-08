"""Repository для работы с задачами (CRUD)."""
import sqlite3
from datetime import date, datetime
from typing import List, Optional
from models.schemas import Task
from repositories.db import get_connection
import logging

logger = logging.getLogger(__name__)


def get_all_tasks(status: str = "active") -> List[Task]:
    """Получить все задачи по статусу.

    Args:
        status: Статус задач (active/done)

    Returns:
        Список объектов Task

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, subject, title, deadline, estimated_hours, priority, status, created_at
            FROM tasks
            WHERE status = ?
            ORDER BY deadline ASC
        """, (status,))

        tasks = []
        for row in cursor.fetchall():
            tasks.append(Task(
                id=row["id"],
                subject=row["subject"],
                title=row["title"],
                deadline=datetime.strptime(row["deadline"], "%Y-%m-%d").date(),
                estimated_hours=row["estimated_hours"],
                priority=row["priority"],
                status=row["status"],
                created_at=datetime.strptime(row["created_at"], "%Y-%m-%d %H:%M:%S") if row["created_at"] else None
            ))
        logger.info(f"Получено {len(tasks)} задач со статусом '{status}'")
        return tasks
    except sqlite3.Error as e:
        logger.error(f"Ошибка получения задач: {e}")
        raise
    finally:
        conn.close()


def create_task(subject: str, title: str, deadline: date,
                estimated_hours: float, priority: str) -> int:
    """Создать новую задачу.

    Args:
        subject: Предмет
        title: Название
        deadline: Дедлайн
        estimated_hours: Оценка часов
        priority: Приоритет (low/medium/high)

    Returns:
        ID созданной задачи

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tasks (subject, title, deadline, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?)
        """, (subject, title, deadline.isoformat(), estimated_hours, priority))
        conn.commit()
        task_id = cursor.lastrowid
        logger.info(f"Создана задача ID={task_id}: {title}")
        return task_id
    except sqlite3.Error as e:
        logger.error(f"Ошибка создания задачи: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def update_task(task_id: int, **kwargs) -> None:
    """Обновить задачу.

    Args:
        task_id: ID задачи
        **kwargs: Поля для обновления (subject, title, deadline, estimated_hours, priority, status)

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        # Преобразуем date в строку
        if "deadline" in kwargs and isinstance(kwargs["deadline"], date):
            kwargs["deadline"] = kwargs["deadline"].isoformat()

        set_clause = ", ".join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [task_id]

        cursor = conn.cursor()
        cursor.execute(f"""
            UPDATE tasks
            SET {set_clause}
            WHERE id = ?
        """, values)
        conn.commit()
        logger.info(f"Обновлена задача ID={task_id}")
    except sqlite3.Error as e:
        logger.error(f"Ошибка обновления задачи: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_task(task_id: int) -> None:
    """Удалить задачу.

    Args:
        task_id: ID задачи

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        logger.info(f"Удалена задача ID={task_id}")
    except sqlite3.Error as e:
        logger.error(f"Ошибка удаления задачи: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def archive_task(task_id: int) -> None:
    """Архивировать задачу (перенести в completed_tasks).

    Args:
        task_id: ID задачи

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Копируем в архив
        cursor.execute("""
            INSERT INTO completed_tasks (original_task_id, subject, title, deadline, estimated_hours)
            SELECT id, subject, title, deadline, estimated_hours
            FROM tasks
            WHERE id = ?
        """, (task_id,))
        # Удаляем из active
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        logger.info(f"Задача ID={task_id} архивирована")
    except sqlite3.Error as e:
        logger.error(f"Ошибка архивирования задачи: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def get_completed_tasks() -> List[Task]:
    """Получить все выполненные задачи из архива.

    Returns:
        Список объектов Task (из completed_tasks)

    Raises:
        sqlite3.Error: если ошибка БД
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, original_task_id, subject, title, deadline, estimated_hours, completed_at
            FROM completed_tasks
            ORDER BY completed_at DESC
        """)

        tasks = []
        for row in cursor.fetchall():
            tasks.append(Task(
                id=row["original_task_id"],
                subject=row["subject"],
                title=row["title"],
                deadline=datetime.strptime(row["deadline"], "%Y-%m-%d").date(),
                estimated_hours=row["estimated_hours"],
                priority="done",
                status="done",
                created_at=datetime.strptime(row["completed_at"], "%Y-%m-%d %H:%M:%S") if row["completed_at"] else None
            ))
        logger.info(f"Получено {len(tasks)} выполненных задач")
        return tasks
    except sqlite3.Error as e:
        logger.error(f"Ошибка получения выполненных задач: {e}")
        raise
    finally:
        conn.close()
