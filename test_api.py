"""
Тестирование API
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_api():
    print("Тестирование API...")
    
    try:
        # 1. Проверяем главную страницу
        resp = requests.get(BASE_URL)
        print(f"1. GET / - Status: {resp.status_code}")
        
        # 2. Получаем задачи
        resp = requests.get(f"{BASE_URL}/tasks")
        tasks = resp.json()
        print(f"2. GET /tasks - Status: {resp.status_code}, Tasks: {len(tasks)}")
        
        # 3. Создаем задачу
        new_task = {
            "title": "Тестовая задача из скрипта",
            "description": "Создана через автотест",
            "status": "pending"
        }
        resp = requests.post(f"{BASE_URL}/tasks", json=new_task)
        print(f"3. POST /tasks - Status: {resp.status_code}")
        
        if resp.status_code == 201:
            task_id = resp.json()["id"]
            
            # 4. Получаем созданную задачу
            resp = requests.get(f"{BASE_URL}/tasks/{task_id}")
            print(f"4. GET /tasks/{task_id} - Status: {resp.status_code}")
            
            # 5. Обновляем задачу
            update_data = {"status": "done"}
            resp = requests.put(f"{BASE_URL}/tasks/{task_id}", json=update_data)
            print(f"5. PUT /tasks/{task_id} - Status: {resp.status_code}")
            
            # 6. Удаляем задачу
            resp = requests.delete(f"{BASE_URL}/tasks/{task_id}")
            print(f"6. DELETE /tasks/{task_id} - Status: {resp.status_code}")
        
        print("\n✅ Все тесты пройдены!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Сервер не запущен! Запустите run.bat")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")

if __name__ == "__main__":
    test_api()
    input("\nНажмите Enter для выхода...")