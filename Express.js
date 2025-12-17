// app.js
const express = require('express');
const app = express();
const PORT = 3000;

// Middleware для обработки JSON
app.use(express.json());

// Временное хранилище задач в памяти (в реальном приложении используйте базу данных)
let tasks = [];
let nextId = 1;

// Вспомогательная функция для поиска задачи по ID
const findTaskById = (id) => {
  return tasks.find(task => task.id === id);
};

// Вспомогательная функция для поиска индекса задачи по ID
const findTaskIndexById = (id) => {
  return tasks.findIndex(task => task.id === id);
};

// 1. GET /tasks - получить список всех задач
app.get('/tasks', (req, res) => {
  try {
    res.status(200).json({
      success: true,
      count: tasks.length,
      data: tasks
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: 'Ошибка при получении списка задач',
      error: error.message
    });
  }
});

// 2. POST /tasks - добавить новую задачу
app.post('/tasks', (req, res) => {
  try {
    const { title, description, completed = false } = req.body;
    
    // Валидация входных данных
    if (!title || title.trim() === '') {
      return res.status(400).json({
        success: false,
        message: 'Заголовок задачи обязателен'
      });
    }
    
    const newTask = {
      id: nextId++,
      title: title.trim(),
      description: description ? description.trim() : '',
      completed: Boolean(completed),
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString()
    };
    
    tasks.push(newTask);
    
    res.status(201).json({
      success: true,
      message: 'Задача успешно создана',
      data: newTask
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: 'Ошибка при создании задачи',
      error: error.message
    });
  }
});

// 3. GET /tasks/:id - получить задачу по ID
app.get('/tasks/:id', (req, res) => {
  try {
    const taskId = parseInt(req.params.id);
    
    if (isNaN(taskId)) {
      return res.status(400).json({
        success: false,
        message: 'Некорректный ID задачи'
      });
    }
    
    const task = findTaskById(taskId);
    
    if (!task) {
      return res.status(404).json({
        success: false,
        message: `Задача с ID ${taskId} не найдена`
      });
    }
    
    res.status(200).json({
      success: true,
      data: task
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: 'Ошибка при получении задачи',
      error: error.message
    });
  }
});

// 4. PUT /tasks/:id - обновить задачу
app.put('/tasks/:id', (req, res) => {
  try {
    const taskId = parseInt(req.params.id);
    
    if (isNaN(taskId)) {
      return res.status(400).json({
        success: false,
        message: 'Некорректный ID задачи'
      });
    }
    
    const taskIndex = findTaskIndexById(taskId);
    
    if (taskIndex === -1) {
      return res.status(404).json({
        success: false,
        message: `Задача с ID ${taskId} не найдена`
      });
    }
    
    const { title, description, completed } = req.body;
    const currentTask = tasks[taskIndex];
    
    // Обновляем только переданные поля
    const updatedTask = {
      ...currentTask,
      title: title !== undefined ? title.trim() : currentTask.title,
      description: description !== undefined ? description.trim() : currentTask.description,
      completed: completed !== undefined ? Boolean(completed) : currentTask.completed,
      updatedAt: new Date().toISOString()
    };
    
    // Валидация обновленного заголовка
    if (updatedTask.title.trim() === '') {
      return res.status(400).json({
        success: false,
        message: 'Заголовок задачи не может быть пустым'
      });
    }
    
    tasks[taskIndex] = updatedTask;
    
    res.status(200).json({
      success: true,
      message: 'Задача успешно обновлена',
      data: updatedTask
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: 'Ошибка при обновлении задачи',
      error: error.message
    });
  }
});

// 5. DELETE /tasks/:id - удалить задачу
app.delete('/tasks/:id', (req, res) => {
  try {
    const taskId = parseInt(req.params.id);
    
    if (isNaN(taskId)) {
      return res.status(400).json({
        success: false,
        message: 'Некорректный ID задачи'
      });
    }
    
    const taskIndex = findTaskIndexById(taskId);
    
    if (taskIndex === -1) {
      return res.status(404).json({
        success: false,
        message: `Задача с ID ${taskId} не найдена`
      });
    }
    
    const deletedTask = tasks[taskIndex];
    tasks.splice(taskIndex, 1);
    
    res.status(200).json({
      success: true,
      message: 'Задача успешно удалена',
      data: deletedTask
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      message: 'Ошибка при удалении задачи',
      error: error.message
    });
  }
});

// Обработка несуществующих маршрутов
app.use((req, res) => {
  res.status(404).json({
    success: false,
    message: `Маршрут ${req.method} ${req.originalUrl} не найден`
  });
});

// Запуск сервера
app.listen(PORT, () => {
  console.log(`Сервер запущен на порту ${PORT}`);
  console.log('Доступные эндпоинты:');
  console.log('GET    /tasks          - Получить все задачи');
  console.log('POST   /tasks          - Создать новую задачу');
  console.log('GET    /tasks/:id      - Получить задачу по ID');
  console.log('PUT    /tasks/:id      - Обновить задачу');
  console.log('DELETE /tasks/:id      - Удалить задачу');
});