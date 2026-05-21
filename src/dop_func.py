def clear_screen():
    print('\033c', end='')

def read_file(filename):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Ошибка: файл {filename} не найден")
        return []


def parse_examiners(lines):
    examiners = []
    for line in lines:
        parts = line.split()
        if len(parts) == 2:
            examiners.append((parts[0], parts[1]))
    return examiners


def parse_students(lines):
    students = []
    for line in lines:
        parts = line.split()
        if len(parts) == 2:
            students.append((parts[0], parts[1]))
    return students