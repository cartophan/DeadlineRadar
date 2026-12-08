"""Главный экран — Dashboard с рисками."""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from services import task_service
from repositories import settings_repo
import logging

logger = logging.getLogger(__name__)


def render():
    """Отрисовать Dashboard."""
    st.title("🎯 DeadlineRadar")

    try:
        # Метрики
        metrics = task_service.get_daily_metrics()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📊 Всего задач", metrics["total_tasks"])
        with col2:
            st.metric("🔴 Критично", metrics["critical_tasks"])
        with col3:
            st.metric("⏱ Часов нужно", f"{metrics['hours_today']:.1f}")

        st.markdown("---")

        # Задачи с риском
        tasks_with_risk = task_service.get_active_tasks_with_risk()

        if not tasks_with_risk:
            st.info("Нет активных задач. Добавьте первую задачу!")
            return

        # Таблица задач
        data = []
        for task, risk_score, status in tasks_with_risk:
            data.append({
                "Риск": status,
                "Предмет": task.subject,
                "Задача": task.title,
                "Дедлайн": task.deadline.strftime("%d.%m.%Y"),
                "Часов": f"{task.estimated_hours:.1f}",
                "Приоритет": task.priority,
                "ID": task.id
            })

        df = pd.DataFrame(data)

        # Кнопки действий для каждой задачи
        st.subheader("📋 Задачи (отсортированы по риску)")

        for idx, row in df.iterrows():
            col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 2, 3, 2, 1, 1, 1])
            with col1:
                st.markdown(f"**{row['Риск']}**")
            with col2:
                st.markdown(f"**{row['Предмет']}**")
            with col3:
                st.markdown(row['Задача'])
            with col4:
                st.markdown(f"📅 {row['Дедлайн']}")
            with col5:
                st.markdown(f"⏱ {row['Часов']}ч")
            with col6:
                if st.button("✓", key=f"done_{row['ID']}"):
                    task_service.complete_task(row['ID'])
                    st.rerun()
            with col7:
                if st.button("🗑", key=f"del_{row['ID']}"):
                    from repositories import task_repo
                    task_repo.delete_task(row['ID'])
                    st.rerun()

        # График загрузки по дням
        st.markdown("---")
        st.subheader("📈 Загрузка по дням")

        settings = settings_repo.get_settings()
        today = datetime.now().date()
        days = []
        hours = []

        for i in range(7):
            day = today + timedelta(days=i)
            days.append(day.strftime("%d.%m"))
            # Подсчёт часов на этот день
            day_hours = sum(
                task.estimated_hours
                for task, _, _ in tasks_with_risk
                if task.deadline >= day
            ) / 7  # Распределяем равномерно
            hours.append(min(day_hours, settings.hours_per_day))

        fig = px.bar(x=days, y=hours, labels={"x": "День", "y": "Часов"},
                     title=f"Загрузка (лимит: {settings.hours_per_day} ч/день)")
        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        logger.error(f"Ошибка отрисовки Dashboard: {e}")
        st.error(f"Ошибка загрузки данных: {e}")
