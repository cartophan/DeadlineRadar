"""Точка входа приложения DeadlineRadar."""
import streamlit as st
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from repositories.db import init_db

# Настройка логирования
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# File handler с ротацией
file_handler = RotatingFileHandler(
    log_dir / "app.log",
    maxBytes=5 * 1024 * 1024,  # 5 MB
    backupCount=3,
    encoding="utf-8"
)
file_handler.setFormatter(logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
))
logger.addHandler(file_handler)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
logger.addHandler(console_handler)

logger.info("Запуск приложения DeadlineRadar")

# Инициализация БД
init_db()

# Настройка страницы
st.set_page_config(
    page_title="DeadlineRadar",
    page_icon="🎯",
    layout="wide"
)

# Sidebar с навигацией
st.sidebar.title("⚙️ Настройки")

# Настройки пользователя
from repositories import settings_repo

settings = settings_repo.get_settings()

with st.sidebar.expander("📊 Параметры"):
    new_hours = st.slider(
        "Часов в день",
        min_value=1.0,
        max_value=16.0,
        value=settings.hours_per_day,
        step=0.5
    )

    weekend_options = st.multiselect(
        "Выходные дни",
        ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        default=settings.weekend_days.split(",")
    )

    if st.button("💾 Сохранить"):
        settings_repo.update_settings(
            hours_per_day=new_hours,
            weekend_days=",".join(weekend_options)
        )
        st.success("Настройки сохранены!")
        st.rerun()

# Экспорт
if st.sidebar.button("📥 Экспорт в CSV"):
    from repositories import task_repo
    import pandas as pd
    from io import StringIO

    tasks = task_repo.get_all_tasks()
    if tasks:
        data = [{
            "subject": t.subject,
            "title": t.title,
            "deadline": t.deadline.isoformat(),
            "estimated_hours": t.estimated_hours,
            "priority": t.priority,
            "status": t.status
        } for t in tasks]
        df = pd.DataFrame(data)
        csv = df.to_csv(index=False)
        st.sidebar.download_button(
            "⬇️ Скачать CSV",
            csv,
            "deadlineradar_export.csv",
            "text/csv"
        )

# Навигация
page = st.sidebar.radio(
    "Навигация",
    ["📊 Dashboard", "➕ Добавить задачу", "📦 Архив"]
)

# Роутинг
if page == "📊 Dashboard":
    from pages import dashboard

    dashboard.render()
elif page == "➕ Добавить задачу":
    from pages import add_task

    add_task.render()
elif page == "📦 Архив":
    from pages import archive

    archive.render()

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**DeadlineRadar v1.0**")
st.sidebar.markdown("📅 Декабрь 2026")
