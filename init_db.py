"""
Инициализация базы данных
"""
from app import init_database

if __name__ == '__main__':
    print("Инициализация базы данных...")
    init_database()
    print("Готово!")