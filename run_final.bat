@echo off
chcp 65001
cls
title ПРАКТИЧЕСКАЯ РАБОТА №11 - Flask + SQLite
color 0A

echo =======================================================
echo    ПРАКТИЧЕСКАЯ РАБОТА №11 - ПОЛНАЯ ВЕРСИЯ
echo    Работа с базой данных в Flask с использованием SQLite
echo =======================================================
echo.

cd /d "D:\repos\flask_sqlalchemy_app"
echo 📁 Текущая папка: %cd%
echo.

echo 🔍 Проверяю Python...
python --version
if errorlevel 1 (
    echo ❌ Python не найден!
    pause
    exit /b 1
)

echo.
echo 📦 Проверяю Flask...
python -c "import flask; print('✅ Flask установлен')" 2>nul
if errorlevel 1 (
    echo ⚠️  Flask не установлен, устанавливаю...
    python -m pip install Flask==3.0.0 --quiet
    echo ✅ Flask установлен
)

echo.
echo 🚀 ЗАПУСКАЮ СЕРВЕР...
echo 🌐 Откройте в браузере: http://127.0.0.1:5000
echo 📁 База данных: tasks.db (создастся автоматически)
echo.
echo 📋 Доступные команды:
echo    GET  /tasks     - все задачи
echo    POST /tasks     - создать задачу
echo    GET  /tasks/1   - задача по ID
echo    PUT  /tasks/1   - обновить задачу
echo    DELETE /tasks/1 - удалить задачу
echo.
echo 🛑 Для остановки: Ctrl+C
echo =======================================================
echo.

python app_final.py

echo.
echo =======================================================
echo                 СЕРВЕР ОСТАНОВЛЕН
echo =======================================================
echo.
pause