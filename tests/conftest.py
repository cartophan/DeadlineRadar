"""Фикстуры для тестов — изолированная тестовая БД."""
import pytest
import os
from pathlib import Path
from repositories import db


@pytest.fixture(autouse=True)
def test_db(monkeypatch, tmp_path):
    """Подменяет основную БД на временную для каждого теста."""
    # Создаём временную БД в tmp_path
    test_db_path = tmp_path / "test_deadlineradar.db"

    # Подменяем DB_PATH через monkeypatch
    monkeypatch.setattr(db, "DB_PATH", test_db_path)

    # Инициализируем схему
    db.init_db()

    yield test_db_path

    # Очистка (tmp_path удаляется автоматически)
