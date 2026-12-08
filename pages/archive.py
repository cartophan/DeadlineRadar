"""Экран архива выполненных задач."""
import streamlit as st
import pandas as pd
from repositories import task_repo
import logging

logger = logging.getLogger(__name__)


def render():
    """Отрисовать архив выполненных задач."""
    st.title("📦 Архив выполненных задач")

    try:
        completed = task_repo.get_completed_tasks()

        if not completed:
            st.info("Архив пуст. Выполните первую задачу!")
            return

        data = []
        for task in completed:
            data.append({
                "Предмет": task.subject,
                "Задача": task.title,
                "Дедлайн": task.deadline.strftime("%d.%m.%Y"),
                "Часов": f"{task.estimated_hours:.1f}",
                "Выполнено": task.created_at.strftime("%d.%m.%Y %H:%M") if task.created_at else "—"
            })

        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.metric("Всего выполнено", len(completed))

    except Exception as e:
        logger.error(f"Ошибка отрисовки архива: {e}")
        st.error(f"Ошибка загрузки архива: {e}")
