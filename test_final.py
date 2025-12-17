"""
Тестирование API для практической работы №11
"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def print_response(response, description=""):
    print(f"\n{description}")
    print(f"Статус: {response.status_code}")
    try:
        print(f"Ответ: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except:
        print(f"Ответ: {response.text}")

def test_all_operations():
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ ПРАКТИЧЕСКОЙ РАБОТЫ №11")
    print("=" * 60)
    
    # 1. Главная страница
    print("\n1. 📄 Главная страница")
    response = requests.get(BASE_URL)
    print(f"   Статус: {response.status_code}")
    print(f"   Тип: {response.headers.get('Content-Type', 'unknown')}")
    
    # 2. Все задачи
    print("\n2. 📋 Получить все задачи")
    response = requests.get(f"{BASE_URL}/tasks")
    print_response(response, "   GET /tasks")
    
    # 3. Поиск
    print("\n3. 🔍 Поиск по заголовку")
    response = requests.get(f"{BASE_URL}/tasks/search?q=лабораторную")
    print_response(response, "   GET /tasks/search?q=лабораторную")
    
    # 4. Сортировка
    print("\n4. 📊 Сортировка по дате")
    response = requests.get(f"{BASE_URL}/tasks?sort=created_at")
    print(f"   Статус: {response.status_code}")
    tasks = response.json()
    print(f"   Найдено задач: {len(tasks)}")
    
    # 5. Создание задачи (CRUD: Create)
    print("\n5. ➕ Создание новой задачи")
    new_task = {
        "title": "Тестовая задача из автотеста",
        "description": "Описание тестовой задачи для проверки CRUD",
        "status": "pending"
    }
    response = requests.post(f"{BASE_URL}/tasks", json=new_task)
    print_response(response, "   POST /tasks")
    
    if response.status_code == 201:
        task_id = response.json()["id"]
        print(f"   Создана задача с ID: {task_id}")
        
        # 6. Получение задачи по ID (CRUD: Read)
        print(f"\n6. 🔍 Получение задачи по ID ({task_id})")
        response = requests.get(f"{BASE_URL}/tasks/{task_id}")
        print_response(response, f"   GET /tasks/{task_id}")
        
        # 7. Обновление задачи (CRUD: Update)
        print(f"\n7. ✏️ Обновление задачи ({task_id})")
        update_data = {
            "title": "Обновленная тестовая задача",
            "status": "done"
        }
        response = requests.put(f"{BASE_URL}/tasks/{task_id}", json=update_data)
        print_response(response, f"   PUT /tasks/{task_id}")
        
        # 8. Удаление задачи (CRUD: Delete)
        print(f"\n8. 🗑️ Удаление задачи ({task_id})")
        response = requests.delete(f"{BASE_URL}/tasks/{task_id}")
        print_response(response, f"   DELETE /tasks/{task_id}")
        
        # 9. Проверка удаления
        print(f"\n9. 🔎 Проверка удаления задачи ({task_id})")
        response = requests.get(f"{BASE_URL}/tasks/{task_id}")
        print(f"   Статус после удаления: {response.status_code}")
    
    print("\n" + "=" * 60)
    print("✅ ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_all_operations()
        input("\nНажмите Enter для выхода...")
    except requests.exceptions.ConnectionError:
        print("\n❌ Ошибка подключения!")
        print("Запустите сервер сначала: python app_final.py")
        print("Или используйте run_final.bat")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        input("\nНажмите Enter для выхода...")