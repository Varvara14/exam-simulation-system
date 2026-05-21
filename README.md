# Exam Simulation System

Многопроцессная симуляция экзаменационной системы на Python.

Проект моделирует:
- очередь студентов;
- работу нескольких экзаменаторов;
- вероятностную систему оценивания;
- синхронизацию процессов;
- динамическое обновление состояния экзамена.

---

# Возможности

- multiprocessing
- обработка очередей
- terminal visualization
- работа с файлами

---

# Структура проекта

```text
.
├── src/
│   ├── main.py
│   ├── dop_func/
│   └── exam_dop/
│
├── data/
│   ├── examiners.txt
│   ├── questions.txt
│   └── students.txt
│
├── README.md
├── LICENSE
└── .gitignore
```

---

# Запуск

```bash
python3 src/main.py
```

---

# Используемые файлы

## examiners.txt

Список экзаменаторов.

Пример:

```text
Stepan
Anna
Ivan
```

---

## students.txt

Список студентов.

Пример:

```text
Alice
Bob
Charlie
```

---

## questions.txt

Банк вопросов.

Пример:

```text
What is polymorphism?
Explain multiprocessing in Python
What is a process?
```

---

# Используемые технологии

- Python 3
- multiprocessing
- queues
- process synchronization
- file I/O

---

# Особенности реализации

- отдельный процесс для каждого экзаменатора;
- вероятностная модель ответов;
- случайные состояния экзаменаторов;
- обновление состояния в реальном времени;
- сортировка студентов по статусам.

---

# Автор

Varya