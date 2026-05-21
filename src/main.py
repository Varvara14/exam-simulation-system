import multiprocessing
import random
import time
import os
from prettytable import PrettyTable
import dop_func
import exam_dop

LUNCH_MIN = 12 
LUNCH_MAX = 18 

STATUS_QUEUE = "Очередь"
STATUS_PASSED = "Сдал"
STATUS_FAILED = "Провалил"

class Question:
    def __init__(self, text):
        self.text = text
        self.words = text.split()
        self.correct_count = 0  
    
    def __str__(self):
        return self.text

class Student:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender 
        self.status = STATUS_QUEUE
        self.exam_time = 0
        self.examiner = None
    
    def is_male(self):
        return self.gender == 'М'
    
    def __str__(self):
        return self.name

class Examiner:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender
        self.total_students = 0
        self.failed_students = 0
        self.work_time = 0
        self.current_student = None
        self.on_lunch = False
    
    def is_male(self):
        return self.gender == 'М'
    
    def __str__(self):
        return self.name

def examiner_process(examiner_data, students_queue, results_queue, status_queue, questions, start_time):
    name, gender = examiner_data
    examiner = Examiner(name, gender)
    
    lunch_time = start_time + 30
    lunch_taken = False
    
    while True:
        current_time = time.time()
        if current_time >= lunch_time and not lunch_taken:
            lunch_taken = True
            lunch_duration = random.uniform(LUNCH_MIN, LUNCH_MAX)
            time.sleep(lunch_duration)
        
        try:
            student_data = students_queue.get(timeout=1)
        except:
            break
        
        if student_data is None:  
            break
        
        student_name, student_gender = student_data
        student = Student(student_name, student_gender)
        examiner.current_student = student_name
        examiner.total_students += 1
        status_queue.put(('current', name, student_name))
        
        exam_duration = random.uniform(len(examiner.name)-1, len(examiner.name)+1)
        start_exam = time.time()
        
        correct_answers = 0
        
        for question_num in range(3):
            question = random.choice(questions)
            words = question.words.copy()
            
            student_answer = exam_dop.choose_word(words, student.is_male())
            
            correct_words = exam_dop.examiner_decides_correct_answers(words)
            
            if student_answer in correct_words:
                correct_answers += 1
                results_queue.put(('correct', question.text))
        
        time.sleep(max(0, exam_duration - (time.time() - start_exam)))
        examiner.work_time += exam_duration
        student.exam_time = exam_duration
        
        mood = exam_dop.examiner_mood()
        
        if mood == -1:
            passed = False
        elif mood == 1:  
            passed = True
        else: 
            passed = correct_answers >= 2  
        
        if passed:
            student.status = STATUS_PASSED
        else:
            student.status = STATUS_FAILED
            examiner.failed_students += 1
        
        student.examiner = name
        
        status_queue.put(('current', name, None))
        results_queue.put(('result', student, examiner))
    
    results_queue.put(('done', examiner))

def display_progress(students, examiners, total_students, questions, elapsed, final=False):
    dop_func.clear_screen()
    
    if not final:
        students_table = PrettyTable()
        students_table.field_names = ["Студент", "Статус"]
        students_table.align["Студент"] = "l"
        students_table.align["Статус"] = "c"
        
        queue = [s for s in students if s.status == STATUS_QUEUE]
        passed = [s for s in students if s.status == STATUS_PASSED]
        failed = [s for s in students if s.status == STATUS_FAILED]
        
        for s in queue:
            students_table.add_row([s.name, s.status])
        for s in passed:
            students_table.add_row([s.name, s.status])
        for s in failed:
            students_table.add_row([s.name, s.status])
        
        print(students_table)
        print()
        
        examiners_table = PrettyTable()
        examiners_table.field_names = ["Экзаменатор", "Текущий студент", "Всего студентов", "Завалил", "Время работы"]
        examiners_table.align = "c"
        
        for e in examiners:
            current = e.current_student if e.current_student else "-"
            examiners_table.add_row([e.name, current, e.total_students, e.failed_students, f"{e.work_time:.2f}"])
        
        print(examiners_table)
        print()
        
        queue_count = len(queue)
        print(f"Осталось в очереди: {queue_count} из {total_students}")
        print(f"Время с момента начала экзамена: {elapsed:.2f}")
    
    else:
        students_table = PrettyTable()
        students_table.field_names = ["Студент", "Статус"]
        students_table.align["Студент"] = "l"
        students_table.align["Статус"] = "c"
        
        passed = [s for s in students if s.status == STATUS_PASSED]
        failed = [s for s in students if s.status == STATUS_FAILED]
        
        passed.sort(key=lambda x: x.name)
        failed.sort(key=lambda x: x.name)
        
        for s in passed:
            students_table.add_row([s.name, s.status])
        for s in failed:
            students_table.add_row([s.name, s.status])
        
        print(students_table)
        print()
        
        examiners_table = PrettyTable()
        examiners_table.field_names = ["Экзаменатор", "Всего студентов", "Завалил", "Время работы"]
        examiners_table.align = "c"
        
        examiners.sort(key=lambda x: x.name)
        for e in examiners:
            examiners_table.add_row([e.name, e.total_students, e.failed_students, f"{e.work_time:.2f}"])
        
        print(examiners_table)
        print()
        
        print(f"Время с момента начала экзамена и до момента его завершения: {elapsed:.2f}")
        
        if passed:
            min_time = min(s.exam_time for s in passed)
            best_students = [s.name for s in passed if abs(s.exam_time - min_time) < 0.01]
            print(f"Имена лучших студентов: {', '.join(best_students)}")
        else:
            print("Имена лучших студентов: нет")
        
        active_examiners = [e for e in examiners if e.total_students > 0]
        if active_examiners:
            min_fail_rate = min(e.failed_students / e.total_students for e in active_examiners)
            best_examiners = [e.name for e in active_examiners if abs(e.failed_students / e.total_students - min_fail_rate) < 0.01]
            print(f"Имена лучших экзаменаторов: {', '.join(best_examiners)}")
        else:
            print("Имена лучших экзаменаторов: нет")
        
        if failed:
            failed_sorted = sorted(failed, key=lambda x: x.exam_time)[:3]
            print(f"Имена студентов, которых после экзамена отчислят: {', '.join(s.name for s in failed_sorted)}")
        else:
            print("Имена студентов, которых после экзамена отчислят: нет")
        
        if questions:
            max_correct = max(q.correct_count for q in questions)
            best_questions = [q.text for q in questions if q.correct_count == max_correct]
            print(f"Лучшие вопросы: {', '.join(best_questions)}")
        else:
            print("Лучшие вопросы: нет")
        
        if total_students > 0:
            pass_rate = len(passed) / total_students
            print(f"Вывод: экзамен {'удался' if pass_rate > 0.85 else 'не удался'}")
        else:
            print("Вывод: нет студентов")

def main():
    examiner_lines = dop_func.read_file('data/examiners.txt')
    student_lines = dop_func.read_file('data/students.txt')
    question_lines = dop_func.read_file('data/questions.txt')
    
    if not examiner_lines:
        print("Ошибка: файл examiners.txt пуст или не найден")
        return
    if not student_lines:
        print("Ошибка: файл students.txt пуст или не найден")
        return
    if not question_lines:
        print("Ошибка: файл questions.txt пуст или не найден")
        return
    
    examiners_data = dop_func.parse_examiners(examiner_lines)
    students_data = dop_func.parse_students(student_lines)
    questions = [Question(line) for line in question_lines]
    
    total_students = len(students_data)
    start_time = time.time()
    
    students_queue = multiprocessing.Queue()
    results_queue = multiprocessing.Queue()
    status_queue = multiprocessing.Queue()
    
    for student in students_data:
        students_queue.put(student)
    
    for _ in range(len(examiners_data)):
        students_queue.put(None)
    
    processes = []
    for examiner in examiners_data:
        p = multiprocessing.Process(
            target=examiner_process,
            args=(examiner, students_queue, results_queue, status_queue, questions, start_time)
        )
        processes.append(p)
        p.start()
    
    students = [Student(name, gender) for name, gender in students_data]
    examiners = [Examiner(name, gender) for name, gender in examiners_data]
    completed_examiners = 0
    examiners_done = [False] * len(examiners_data)

    while completed_examiners < len(examiners_data):
        while not status_queue.empty():
            msg = status_queue.get()
            if msg[0] == 'current':
                _, name, current_student = msg
                for e in examiners:
                    if e.name == name:
                        e.current_student = current_student
                        break
        
        while not results_queue.empty():
            result = results_queue.get()
            
            if isinstance(result, tuple) and len(result) == 2 and result[0] == 'correct':
                question_text = result[1]
                for q in questions:
                    if q.text == question_text:
                        q.correct_count += 1
                        break
                continue
            
            if result[0] == 'done':
                examiner = result[1]
                for i, e in enumerate(examiners):
                    if e.name == examiner.name and not examiners_done[i]:
                        examiners_done[i] = True
                        completed_examiners += 1
                        e.total_students = examiner.total_students
                        e.failed_students = examiner.failed_students
                        e.work_time = examiner.work_time
                        break
            elif result[0] == 'result':
                _, student, examiner = result
                for s in students:
                    if s.name == student.name:
                        s.status = student.status
                        s.exam_time = student.exam_time
                        s.examiner = student.examiner
                        break
                for e in examiners:
                    if e.name == examiner.name:
                        e.total_students = examiner.total_students
                        e.failed_students = examiner.failed_students
                        e.work_time = examiner.work_time
                        break
        
        queue_empty = students_queue.empty()
        any_busy = any(e.current_student is not None for e in examiners)
        
        if queue_empty and not any_busy and completed_examiners < len(examiners_data):
            for _ in range(len(examiners_data) - completed_examiners):
                students_queue.put(None)
        
        if completed_examiners < len(examiners_data):
            elapsed = time.time() - start_time
            display_progress(students, examiners, total_students, questions, elapsed)
            time.sleep(0.5)
    
    for p in processes:
        if p.is_alive():
            p.terminate()
            p.join(timeout=1)
    
    elapsed = time.time() - start_time
    display_progress(students, examiners, total_students, questions, elapsed, final=True)


if __name__ == "__main__":
    try:
        multiprocessing.set_start_method('spawn', force=True)
    except RuntimeError:
        pass 
    main()