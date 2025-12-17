"""
ПРАКТИЧЕСКАЯ РАБОТА №11 - ИСПРАВЛЕННАЯ ВЕРСИЯ
Flask + SQLite CRUD API с правильной кодировкой
"""

from flask import Flask, jsonify, request, make_response
import sqlite3
import os
import json
from datetime import datetime
import sys

app = Flask(__name__)

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

DB_PATH = os.path.join(os.path.dirname(__file__), 'tasks.db')

def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
 
    c.execute("SELECT COUNT(*) FROM tasks")
    count = c.fetchone()[0]
    
    if count == 0:
        tasks = [
            ('Сделать лабораторную работу', 'Завершить ЛР11 по SQLAlchemy', 'pending'),
            ('Подготовить отчет', 'Написать выводы по практической работе', 'done'),
            ('Изучить Flask', 'Освоить веб-фреймворк Flask', 'pending'),
        ]
        
        c.executemany('INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)', tasks)
        print(f"✅ Добавлено тестовых задач: {len(tasks)}")
    
    conn.commit()
    conn.close()

class UTF8JsonEncoder(json.JSONEncoder):
    def __init__(self, **kwargs):
        kwargs['ensure_ascii'] = False  
        super().__init__(**kwargs)

app.json_encoder = UTF8JsonEncoder
app.config['JSON_AS_ASCII'] = False 
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True

# ================ ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ================

def json_response(data, status=200):
    """Создает JSON ответ с правильной кодировкой"""
    response = make_response(json.dumps(data, ensure_ascii=False, indent=2))
    response.headers['Content-Type'] = 'application/json; charset=utf-8'
    response.status_code = status
    return response

def get_db_connection():
    """Создает подключение к базе данных с правильной кодировкой"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA encoding = "UTF-8"')
    return conn

# ================ HTML ГЛАВНАЯ СТРАНИЦА ================

@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Практическая работа №11</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #2c3e50; }
            .success { color: green; font-weight: bold; }
            .card { background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }
            .endpoint { background: #e9ecef; padding: 10px; border-radius: 4px; margin: 5px 0; }
            pre { background: #f8f9fa; padding: 15px; border-radius: 5px; overflow-x: auto; }
        </style>
    </head>
    <body>
        <h1><span class="success">✅</span> Практическая работа №11 - РАБОТАЕТ!</h1>
        <h2>Flask + SQLite CRUD API (исправленная кодировка)</h2>
        
        <div class="card">
            <h3>📊 Информация:</h3>
            <p><strong>Путь к проекту:</strong> D:\\repos\\flask_sqlalchemy_app</p>
            <p><strong>База данных:</strong> tasks.db</p>
            <p><strong>Время запуска:</strong> ''' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '''</p>
        </div>
        
        <div class="card">
            <h3>📋 Основное задание (CRUD операции):</h3>
            <div class="endpoint"><strong>GET</strong> <a href="/tasks">/tasks</a> - получить список всех задач</div>
            <div class="endpoint"><strong>POST</strong> /tasks - добавить новую задачу</div>
            <div class="endpoint"><strong>GET</strong> <a href="/tasks/1">/tasks/1</a> - получить задачу по ID</div>
            <div class="endpoint"><strong>PUT</strong> /tasks/1 - обновить задачу</div>
            <div class="endpoint"><strong>DELETE</strong> /tasks/1 - удалить задачу</div>
        </div>
        
        <div class="card">
            <h3>🔍 Дополнительное задание:</h3>
            <div class="endpoint"><strong>GET</strong> <a href="/tasks/search?q=лабораторную">/tasks/search?q=лабораторную</a> - поиск по заголовку</div>
            <div class="endpoint"><strong>GET</strong> <a href="/tasks?sort=created_at">/tasks?sort=created_at</a> - сортировка по дате создания</div>
        </div>
        
        <div class="card">
            <h3>🧪 Примеры для тестирования:</h3>
            <pre><code># 1. Создать задачу
curl -X POST http://127.0.0.1:5000/tasks ^
  -H "Content-Type: application/json" ^
  -d "{\\"title\\": \\"Новая задача\\", \\"description\\": \\"Описание\\", \\"status\\": \\"pending\\"}"

# 2. Все задачи
curl http://127.0.0.1:5000/tasks

# 3. Поиск
curl http://127.0.0.1:5000/tasks/search?q=лабораторную

# 4. Сортировка
curl http://127.0.0.1:5000/tasks?sort=created_at</code></pre>
        </div>
        
        <div class="card">
            <h3>⚠️ Если видите \u0412\u0438... вместо русских букв:</h3>
            <p>Установите расширение <a href="https://chrome.google.com/webstore/detail/json-viewer/gbmdgpbipfallnflgajpaliibnhdgobh" target="_blank">JSON Viewer</a> для Chrome</p>
            <p>Или используйте <strong>Postman</strong> для тестирования API</p>
        </div>
    </body>
    </html>
    '''

# ================ API ЭНДПОИНТЫ ================

# 1. GET /tasks - получить список задач
@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Получить все задачи (с возможностью сортировки)"""
    sort_by = request.args.get('sort', 'id')
    
    conn = get_db_connection()
    c = conn.cursor()
    
    if sort_by == 'created_at':
        c.execute("SELECT * FROM tasks ORDER BY created_at DESC")
    elif sort_by == 'title':
        c.execute("SELECT * FROM tasks ORDER BY title ASC")
    elif sort_by == 'status':
        c.execute("SELECT * FROM tasks ORDER BY status ASC")
    else:
        c.execute("SELECT * FROM tasks ORDER BY id ASC")
    
    tasks = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return json_response(tasks)

# 2. GET /tasks/search?q=слово - поиск по заголовку
@app.route('/tasks/search', methods=['GET'])
def search_tasks():
    """Поиск задач по заголовку"""
    query = request.args.get('q', '')
    
    if not query:
        return json_response({'error': 'Параметр q обязателен'}, 400)
    
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute("SELECT * FROM tasks WHERE title LIKE ?", ('%' + query + '%',))
    tasks = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return json_response(tasks)

# 3. GET /tasks/<id> - получить задачу по ID
@app.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Получить задачу по ID"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = c.fetchone()
    conn.close()
    
    if task:
        return json_response(dict(task))
    else:
        return json_response({'error': 'Задача не найдена'}, 404)

# 4. POST /tasks - добавить задачу
@app.route('/tasks', methods=['POST'])
def create_task():
    """Создать новую задачу"""
    data = request.get_json()
    
    if not data or 'title' not in data:
        return json_response({'error': 'Поле title обязательно'}, 400)
    
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO tasks (title, description, status) 
        VALUES (?, ?, ?)
    ''', (
        data.get('title'),
        data.get('description', ''),
        data.get('status', 'pending')
    ))
    
    task_id = c.lastrowid
    conn.commit()
    
    # Получаем созданную задачу
    c.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = dict(c.fetchone())
    
    conn.close()
    return json_response(task, 201)

# 5. PUT /tasks/<id> - обновить задачу
@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Обновить существующую задачу"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Проверяем существование задачи
    c.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
    if not c.fetchone():
        conn.close()
        return json_response({'error': 'Задача не найдена'}, 404)
    
    data = request.get_json()
    if not data:
        conn.close()
        return json_response({'error': 'Нет данных для обновления'}), 400
    
    # Подготавливаем запрос на обновление
    updates = []
    values = []
    
    if 'title' in data:
        updates.append("title = ?")
        values.append(data['title'])
    
    if 'description' in data:
        updates.append("description = ?")
        values.append(data['description'])
    
    if 'status' in data:
        if data['status'] not in ['pending', 'done']:
            conn.close()
            return json_response({'error': 'Статус должен быть "pending" или "done"'}, 400)
        updates.append("status = ?")
        values.append(data['status'])
    
    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        set_clause = ", ".join(updates)
        values.append(task_id)
        
        c.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", values)
        conn.commit()
    
    # Получаем обновленную задачу
    c.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = dict(c.fetchone())
    
    conn.close()
    return json_response(task)

# 6. DELETE /tasks/<id> - удалить задачу
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Удалить задачу"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Проверяем существование задачи
    c.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
    if not c.fetchone():
        conn.close()
        return json_response({'error': 'Задача не найдена'}, 404)
    
    c.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    
    return json_response({'message': 'Задача успешно удалена'}, 200)

# ================ ЗАПУСК СЕРВЕРА ================

if __name__ == '__main__':
    print("=" * 60)
    print("ПРАКТИЧЕСКАЯ РАБОТА №11 - ИСПРАВЛЕННАЯ КОДИРОВКА")
    print("=" * 60)
    
    # Инициализируем базу данных
    init_db()
    
    print(f"📁 Путь к проекту: {os.path.dirname(__file__)}")
    print(f"🗄️  База данных: {DB_PATH}")
    print(f"🌐 Сервер запущен: http://127.0.0.1:5000")
    print("=" * 60)
    
    print("\n📋 Проверьте в браузере:")
    print("  • http://127.0.0.1:5000/        - документация")
    print("  • http://127.0.0.1:5000/tasks   - все задачи (установите JSON Viewer)")
    print("  • http://127.0.0.1:5000/tasks/1 - задача с ID=1")
    print("  • http://127.0.0.1:5000/tasks/search?q=лабораторную - поиск")
    print("  • http://127.0.0.1:5000/tasks?sort=created_at - сортировка")
    
    print("\n📌 Для красивого отображения JSON установите:")
    print("  • Расширение JSON Viewer для браузера")
    print("  • Или используйте Postman для тестирования API")
    
    print("\n🛑 Для остановки сервера нажмите Ctrl+C")
    print("=" * 60)
    
    # Запускаем сервер
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True,
        use_reloader=False
    )