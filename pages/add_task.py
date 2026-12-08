"""Форма добавления новой задачи."""
import streamlit as st
from datetime import date, timedelta
from services import task_service
import logging

logger = logging.getLogger(__name__)


def render():
    """Отрисовать форму добавления задачи."""
    st.title("➕ Добавить задачу")

    with st.form("add_task_form"):
        subject = st.selectbox(
            "Предмет",
            ["Математика", "Физика", "Программирование", "Английский", "Другое"]
        )

        title = st.text_input("Название задачи", placeholder="Курсовая работа")

        deadline = st.date_input(
            "Дедлайн",
            min_value=date.today(),
            max_value=date.today() + timedelta(days=365)
        )

        estimated_hours = st.number_input(
            "Оценка часов",
            min_value=0.5,
            max_value=200.0,
            value=5.0,
            step=0.5
        )

        priority = st.selectbox(
            "Приоритет",
            ["high", "medium", "low"],
            format_func=lambda x: {"high": "🔴 Высокий", "medium": "🟡 Средний", "low": "🟢 Низкий"}[x]
        )

        submitted = st.form_submit_button("Добавить задачу")

        if submitted:
            try:
                if not title.strip():
                    st.error("Название не может быть пустым")
                else:
                    task_id = task_service.add_task(
                        subject=subject,
                        title=title.strip(),
                        deadline=deadline,
                        estimated_hours=estimated_hours,
                        priority=priority
                    )
                    st.success(f"✅ Задача добавлена (ID={task_id})")
                    logger.info(f"Пользователь добавил задачу: {title}")
            except ValueError as e:
                st.error(f"❌ Ошибка: {e}")
            except Exception as e:
                logger.error(f"Ошибка добавления задачи: {e}")
                st.error(f"❌ Не удалось добавить задачу: {e}")
