#!/bin/bash

echo "========================================="
echo "Запуск тестов News App"
echo "========================================="

# Проверка установки pytest
if ! command -v pytest &> /dev/null; then
    echo "pytest не установлен. Установка..."
    pip install pytest pytest-cov
fi

echo ""
echo "Запуск всех тестов..."
echo ""

pytest tests/ -v --cov=app --cov-report=term-missing

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================="
    echo "✅ Все тесты прошли успешно!"
    echo "========================================="
else
    echo ""
    echo "========================================="
    echo "❌ Некоторые тесты не прошли"
    echo "========================================="
    exit 1
fi
