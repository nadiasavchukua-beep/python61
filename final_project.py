import json
import uuid

DATA_FILE = "data.json"
REPORT_FILE = "report.txt"


def generate_student_id():
    return "ST-" + uuid.uuid4().hex[:8].upper()


def normalize_student_id(student_id):
    """Прибирає пробіли, переводить у великі літери, додає префікс ST- за потреби"""
    student_id = str(student_id).strip().upper()
    if student_id and not student_id.startswith("ST-"):
        student_id = "ST-" + student_id
    return student_id


class Student:
    def __init__(self, name, age, email, student_id=None):
        # якщо id не передали — генеруємо новий
        self.id = student_id if student_id else generate_student_id()
        self.name = name
        self.age = age
        self.email = email
        self.course_ids = []       # список id курсів, на які записаний
        self.grades = {}           # {course_id: [оцінки]}

    def add_course(self, course_id):
        if course_id not in self.course_ids:
            self.course_ids.append(course_id)

    def remove_course(self, course_id):
        if course_id in self.course_ids:
            self.course_ids.remove(course_id)
        if course_id in self.grades:
            del self.grades[course_id]

    def add_grade(self, course_id, grade):
        if course_id not in self.course_ids:
            raise ValueError("Студент не записаний на цей курс")
        if grade < 1 or grade > 12:
            raise ValueError("Оцінка має бути від 1 до 12")
        if course_id not in self.grades:
            self.grades[course_id] = []
        self.grades[course_id].append(grade)

    def average_grade(self):
        all_grades = []
        for grades in self.grades.values():
            all_grades.extend(grades)
        if len(all_grades) == 0:
            return 0
        return sum(all_grades) / len(all_grades)

    def average_grade_by_course(self, course_id):
        grades = self.grades.get(course_id, [])
        if len(grades) == 0:
            return 0
        return sum(grades) / len(grades)

    def has_grades(self):
        return len(self.grades) > 0

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "email": self.email,
            "course_ids": self.course_ids,
            "grades": self.grades,
        }

    @staticmethod
    def from_dict(data):
        s = Student(data["name"], data["age"], data["email"], data["id"])
        s.course_ids = data.get("course_ids", [])
        # JSON зберігає ключі словника як рядки, тому повертаємо їх в int
        for c_id, c_grades in data.get("grades", {}).items():
            s.grades[int(c_id)] = c_grades
        return s

    def __str__(self):
        return (f"ID: {self.id}, "
                f"ПІБ: {self.name}, "
                f"Вік: {self.age}, "
                f"Email: {self.email}, "
                f"Курсів: {len(self.course_ids)}, "
                f"Середній бал: {self.average_grade():.2f}")


class Course:
    def __init__(self, course_id, title, teacher):
        self.id = course_id
        self.title = title
        self.teacher = teacher
        self.student_ids = []

    def add_student(self, student_id):
        if student_id not in self.student_ids:
            self.student_ids.append(student_id)

    def remove_student(self, student_id):
        if student_id in self.student_ids:
            self.student_ids.remove(student_id)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "teacher": self.teacher,
            "student_ids": self.student_ids,
        }

    @staticmethod
    def from_dict(data):
        c = Course(data["id"], data["title"], data["teacher"])
        c.student_ids = data.get("student_ids", [])
        return c

    def __str__(self):
        return (f"ID: {self.id}, "
                f"Назва: {self.title}, "
                f"Викладач: {self.teacher}, "
                f"Студентів: {len(self.student_ids)}")


class EducationCenter:
    def __init__(self):
        self.students = []
        self.courses = []
        self.next_course_id = 1

    # ---------- пошук ----------
    def find_student_by_id(self, student_id):
        s_id = normalize_student_id(student_id)
        for s in self.students:
            if s.id == s_id:
                return s
        return None

    def find_course_by_id(self, course_id):
        for c in self.courses:
            if c.id == course_id:
                return c
        return None

    def find_students_by_name(self, name_part):
        name_part = name_part.lower()
        result = []
        for s in self.students:
            if name_part in s.name.lower():
                result.append(s)
        return result

    # ---------- студенти ----------
    def add_student(self, name, age, email):
        s = Student(name, age, email)
        self.students.append(s)
        return s

    def delete_student(self, student_id):
        s = self.find_student_by_id(student_id)
        if s is None:
            return False
        self.students.remove(s)
        # прибираємо студента з усіх курсів
        for c in self.courses:
            c.remove_student(s.id)
        return True

    def edit_student(self, student_id, new_name=None, new_age=None, new_email=None):
        s = self.find_student_by_id(student_id)
        if s is None:
            return False
        if new_name:
            s.name = new_name
        if new_age:
            s.age = new_age
        if new_email:
            s.email = new_email
        return True

    # ---------- курси ----------
    def add_course(self, title, teacher):
        c = Course(self.next_course_id, title, teacher)
        self.courses.append(c)
        self.next_course_id += 1
        return c

    def edit_course(self, course_id, new_title=None, new_teacher=None):
        c = self.find_course_by_id(course_id)
        if c is None:
            return False
        if new_title:
            c.title = new_title
        if new_teacher:
            c.teacher = new_teacher
        return True

    def delete_course(self, course_id):
        c = self.find_course_by_id(course_id)
        if c is None:
            return False
        self.courses.remove(c)
        # прибираємо курс і оцінки за нього в кожного студента
        for s in self.students:
            s.remove_course(course_id)
        return True

    # ---------- запис / оцінки ----------
    def enroll_student_to_course(self, student_id, course_id):
        s = self.find_student_by_id(student_id)
        c = self.find_course_by_id(course_id)
        if s is None:
            raise ValueError("Студента з таким ID не знайдено")
        if c is None:
            raise ValueError("Курс з таким ID не знайдено")
        s.add_course(c.id)
        c.add_student(s.id)

    def expel_student_from_course(self, student_id, course_id):
        s = self.find_student_by_id(student_id)
        c = self.find_course_by_id(course_id)
        if s is None:
            raise ValueError("Студента з таким ID не знайдено")
        if c is None:
            raise ValueError("Курс з таким ID не знайдено")
        s.remove_course(c.id)
        c.remove_student(s.id)

    def add_grade_to_student(self, student_id, course_id, grade):
        s = self.find_student_by_id(student_id)
        c = self.find_course_by_id(course_id)
        if s is None:
            raise ValueError("Студента з таким ID не знайдено")
        if c is None:
            raise ValueError("Курс з таким ID не знайдено")
        s.add_grade(c.id, grade)

    # ---------- сортування / фільтри ----------
    def get_sorted_students_by_name(self):
        return sorted(self.students, key=lambda s: s.name.lower())

    def get_sorted_students_by_avg_grade(self):
        return sorted(self.students, key=lambda s: s.average_grade(), reverse=True)

    def get_best_student(self):
        with_grades = [s for s in self.students if s.has_grades()]
        if len(with_grades) == 0:
            return None
        return max(with_grades, key=lambda s: s.average_grade())

    def get_students_by_course(self, course_id):
        return [s for s in self.students if course_id in s.course_ids]

    def get_students_with_avg_above(self, min_avg):
        return [s for s in self.students if s.average_grade() > min_avg]

    def get_students_without_grades(self):
        return [s for s in self.students if not s.has_grades()]

    def get_students_without_courses(self):
        return [s for s in self.students if len(s.course_ids) == 0]

    # ---------- статистика ----------
    def get_avg_grade_of_center(self):
        all_grades = []
        for s in self.students:
            for grades in s.grades.values():
                all_grades.extend(grades)
        if len(all_grades) == 0:
            return 0
        return sum(all_grades) / len(all_grades)

    # ---------- JSON ----------
    def to_dict(self):
        return {
            "next_course_id": self.next_course_id,
            "students": [s.to_dict() for s in self.students],
            "courses": [c.to_dict() for c in self.courses],
        }

    def save_to_json(self, filename=DATA_FILE):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=4)

    def load_from_json(self, filename=DATA_FILE):
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.students = [Student.from_dict(s_d) for s_d in data.get("students", [])]
        self.courses = [Course.from_dict(c_d) for c_d in data.get("courses", [])]
        self.next_course_id = data.get("next_course_id", 1)

    # ---------- звіт ----------
    def build_report(self):
        lines = []
        lines.append("ЗВІТ НАВЧАЛЬНОГО ЦЕНТРУ")
        lines.append("")

        # 1. Загальна інформація
        lines.append("ЗАГАЛЬНА ІНФОРМАЦІЯ")
        lines.append(f"Кількість студентів: {len(self.students)}")
        lines.append(f"Кількість курсів: {len(self.courses)}")
        lines.append(f"Середній бал навчального центру: {self.get_avg_grade_of_center():.2f}")
        best = self.get_best_student()
        if best:
            lines.append(f"Найкращий студент: {best.id}, {best.name}, "
                         f"середній бал: {best.average_grade():.2f}")
        else:
            lines.append("Найкращий студент: немає оцінок")
        lines.append("")

        # 2. Список студентів
        lines.append("СПИСОК СТУДЕНТІВ")
        if len(self.students) == 0:
            lines.append("Студентів немає")
        for i, s in enumerate(self.students, 1):
            lines.append(f"{i}. {s.id}, {s.name}, {s.age} років, {s.email}, "
                         f"курсів: {len(s.course_ids)}, "
                         f"середній бал: {s.average_grade():.2f}")
        lines.append("")

        # 3. Список курсів
        lines.append("СПИСОК КУРСІВ")
        if len(self.courses) == 0:
            lines.append("Курсів немає")
        for i, c in enumerate(self.courses, 1):
            lines.append(f"{i}. {c.title}, викладач: {c.teacher}, "
                         f"студентів: {len(c.student_ids)}")
        lines.append("")

        # 4. Студенти без курсів
        lines.append("СТУДЕНТИ БЕЗ КУРСІВ")
        without_courses = self.get_students_without_courses()
        if len(without_courses) == 0:
            lines.append("Студентів без курсів немає")
        for i, s in enumerate(without_courses, 1):
            lines.append(f"{i}. {s.id}, {s.name}, {s.email}")
        lines.append("")

        # 5. Студенти без оцінок
        lines.append("СТУДЕНТИ БЕЗ ОЦІНОК")
        without_grades = self.get_students_without_grades()
        if len(without_grades) == 0:
            lines.append("Студентів без оцінок немає")
        for i, s in enumerate(without_grades, 1):
            lines.append(f"{i}. {s.id}, {s.name}, {s.email}")
        lines.append("")

        # 6. Інформація по курсах
        lines.append("ІНФОРМАЦІЯ ПО КУРСАХ")
        lines.append("")
        for c in self.courses:
            lines.append(f"КУРС: {c.title}")
            lines.append(f"Викладач: {c.teacher}")
            students_on_course = self.get_students_by_course(c.id)
            if len(students_on_course) == 0:
                lines.append("На курс поки не записано студентів")
            else:
                lines.append("Студенти:")
                for i, s in enumerate(students_on_course, 1):
                    lines.append(f"{i}. {s.id}, {s.name}, середній бал за курс: "
                                 f"{s.average_grade_by_course(c.id):.2f}")
            lines.append("")

        return "\n".join(lines)

    def save_report(self, filename=REPORT_FILE):
        with open(filename, "w", encoding="utf-8") as f:
            f.write(self.build_report())


class App:
    def __init__(self):
        self.center = EducationCenter()
        self.is_running = True
        self.actions = {
            1: self.add_student_menu,
            2: self.show_students_menu,
            3: self.search_student_menu,
            4: self.delete_student_menu,
            5: self.add_course_menu,
            6: self.show_courses_menu,
            7: self.enroll_student_menu,
            8: self.add_grade_menu,
            9: self.student_info_menu,
            10: self.sort_students_menu,
            11: self.statistics_menu,
            12: self.save_menu,
            13: self.load_menu,
            14: self.edit_student_menu,
            15: self.edit_course_menu,
            16: self.delete_course_menu,
            17: self.expel_student_menu,
            18: self.filter_students_menu,
            19: self.report_menu,
            0: self.exit_program,
        }

    def run(self):
        while self.is_running:
            self.show_main_menu()
            choice = self.input_int("Ваш вибір: ", 0, 19)
            action = self.actions[choice]
            action()
            if self.is_running:
                self.pause()

    # ---------- допоміжні методи вводу ----------
    def input_int(self, prompt, min_value=None, max_value=None):
        while True:
            try:
                value = int(input(prompt))
            except ValueError:
                print("Помилка: введіть ціле число!")
                continue
            if min_value is not None and value < min_value:
                print(f"Число має бути не менше {min_value}")
                continue
            if max_value is not None and value > max_value:
                print(f"Число має бути не більше {max_value}")
                continue
            return value

    def input_float(self, prompt):
        while True:
            try:
                return float(input(prompt))
            except ValueError:
                print("Помилка: введіть число!")

    def input_not_empty(self, prompt):
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("Поле не може бути порожнім!")

    def pause(self):
        input("\nНатисніть Enter, щоб продовжити...")

    def show_main_menu(self):
        print("\n" + "=" * 40)
        print("СИСТЕМА ОБЛІКУ НАВЧАЛЬНОГО ЦЕНТРУ")
        print("=" * 40)
        print("1.  Додати студента")
        print("2.  Показати всіх студентів")
        print("3.  Знайти студента за іменем")
        print("4.  Видалити студента")
        print("5.  Додати курс")
        print("6.  Показати всі курси")
        print("7.  Записати студента на курс")
        print("8.  Поставити оцінку студенту")
        print("9.  Показати повну інформацію про студента")
        print("10. Сортувати студентів")
        print("11. Показати статистику")
        print("12. Зберегти дані у JSON")
        print("13. Завантажити дані з JSON")
        print("14. Редагувати студента")
        print("15. Редагувати курс")
        print("16. Видалити курс")
        print("17. Відрахувати студента з курсу")
        print("18. Фільтрувати студентів")
        print("19. Створити звіт у файл")
        print("0.  Вийти")

    def print_students(self, students):
        if len(students) == 0:
            print("Студентів не знайдено")
            return
        for i, s in enumerate(students, 1):
            print(f"{i}. {s}")

    # ---------- пункти меню 1-13 ----------
    def add_student_menu(self):
        name = self.input_not_empty("ПІБ студента: ")
        age = self.input_int("Вік: ", 5, 120)
        email = self.input_not_empty("Email: ")
        s = self.center.add_student(name, age, email)
        print(f"Студента додано! Його ID: {s.id}")

    def show_students_menu(self):
        self.print_students(self.center.students)

    def search_student_menu(self):
        name_part = self.input_not_empty("Введіть ім'я (або частину): ")
        found = self.center.find_students_by_name(name_part)
        self.print_students(found)

    def delete_student_menu(self):
        student_id = self.input_not_empty("ID студента: ")
        if self.center.delete_student(student_id):
            print("Студента видалено")
        else:
            print("Студента з таким ID не знайдено")

    def add_course_menu(self):
        title = self.input_not_empty("Назва курсу: ")
        teacher = self.input_not_empty("Викладач: ")
        c = self.center.add_course(title, teacher)
        print(f"Курс додано! Його ID: {c.id}")

    def show_courses_menu(self):
        if len(self.center.courses) == 0:
            print("Курсів поки немає")
            return
        for c in self.center.courses:
            print(c)

    def enroll_student_menu(self):
        student_id = self.input_not_empty("ID студента: ")
        course_id = self.input_int("ID курсу: ")
        try:
            self.center.enroll_student_to_course(student_id, course_id)
            print("Студента записано на курс")
        except ValueError as e:
            print(f"Помилка: {e}")

    def add_grade_menu(self):
        student_id = self.input_not_empty("ID студента: ")
        course_id = self.input_int("ID курсу: ")
        grade = self.input_int("Оцінка (1-12): ", 1, 12)
        try:
            self.center.add_grade_to_student(student_id, course_id, grade)
            print("Оцінку додано")
        except ValueError as e:
            print(f"Помилка: {e}")

    def student_info_menu(self):
        student_id = self.input_not_empty("ID студента: ")
        s = self.center.find_student_by_id(student_id)
        if s is None:
            print("Студента з таким ID не знайдено")
            return
        print(s)
        if len(s.course_ids) == 0:
            print("Курсів немає")
            return
        print("Курси:")
        for c_id in s.course_ids:
            c = self.center.find_course_by_id(c_id)
            title = c.title if c else f"(курс {c_id})"
            grades = s.grades.get(c_id, [])
            print(f"  - {title}: оцінки {grades}, "
                  f"середній бал: {s.average_grade_by_course(c_id):.2f}")

    def sort_students_menu(self):
        print("1. За ім'ям")
        print("2. За середнім балом")
        choice = self.input_int("Ваш вибір: ", 1, 2)
        if choice == 1:
            self.print_students(self.center.get_sorted_students_by_name())
        else:
            self.print_students(self.center.get_sorted_students_by_avg_grade())

    def statistics_menu(self):
        print(f"Кількість студентів: {len(self.center.students)}")
        print(f"Кількість курсів: {len(self.center.courses)}")
        print(f"Середній бал центру: {self.center.get_avg_grade_of_center():.2f}")
        best = self.center.get_best_student()
        if best:
            print(f"Найкращий студент: {best.id}, {best.name}, "
                  f"середній бал: {best.average_grade():.2f}")
        else:
            print("Найкращий студент: немає оцінок")

    def save_menu(self):
        self.center.save_to_json()
        print(f"Дані збережено у файл {DATA_FILE}")

    def load_menu(self):
        try:
            self.center.load_from_json()
            print(f"Дані завантажено з файлу {DATA_FILE}")
        except FileNotFoundError:
            print(f"Файл {DATA_FILE} не знайдено. Спочатку збережіть дані")
        except json.JSONDecodeError:
            print(f"Файл {DATA_FILE} пошкоджено або має неправильний формат")

    # ---------- домашнє завдання: пункти 14-19 ----------
    def edit_student_menu(self):
        student_id = self.input_not_empty("ID студента: ")
        s = self.center.find_student_by_id(student_id)
        if s is None:
            print("Студента з таким ID не знайдено")
            return
        print(f"Поточні дані: {s}")
        print("Введіть нове значення або Enter, щоб залишити старе")

        new_name = input(f"ПІБ [{s.name}]: ").strip()
        if new_name:
            s.name = new_name

        new_age = input(f"Вік [{s.age}]: ").strip()
        if new_age:
            if new_age.isdigit() and 5 <= int(new_age) <= 120:
                s.age = int(new_age)
            else:
                print("Некоректний вік — залишаю старий")

        new_email = input(f"Email [{s.email}]: ").strip()
        if new_email:
            s.email = new_email

        print("Дані студента оновлено")

    def edit_course_menu(self):
        course_id = self.input_int("ID курсу: ")
        c = self.center.find_course_by_id(course_id)
        if c is None:
            print("Курсу з таким ID не знайдено")
            return
        print(f"Поточні дані: {c}")
        print("Введіть нове значення або Enter, щоб залишити старе")

        new_title = input(f"Назва [{c.title}]: ").strip()
        if new_title:
            c.title = new_title

        new_teacher = input(f"Викладач [{c.teacher}]: ").strip()
        if new_teacher:
            c.teacher = new_teacher

        print("Дані курсу оновлено")

    def delete_course_menu(self):
        course_id = self.input_int("ID курсу: ")
        if self.center.delete_course(course_id):
            print("Курс видалено (разом із записами та оцінками студентів)")
        else:
            print("Курсу з таким ID не знайдено")

    def expel_student_menu(self):
        student_id = self.input_not_empty("ID студента: ")
        course_id = self.input_int("ID курсу: ")
        try:
            self.center.expel_student_from_course(student_id, course_id)
            print("Студента відраховано з курсу")
        except ValueError as e:
            print(f"Помилка: {e}")

    def filter_students_menu(self):
        print("1. Студенти конкретного курсу")
        print("2. Студенти з середнім балом вище заданого")
        print("3. Студенти без оцінок")
        print("4. Студенти без курсів")
        choice = self.input_int("Ваш вибір: ", 1, 4)

        if choice == 1:
            course_id = self.input_int("ID курсу: ")
            if self.center.find_course_by_id(course_id) is None:
                print("Курсу з таким ID не знайдено")
                return
            self.print_students(self.center.get_students_by_course(course_id))
        elif choice == 2:
            min_avg = self.input_float("Мінімальний середній бал: ")
            self.print_students(self.center.get_students_with_avg_above(min_avg))
        elif choice == 3:
            self.print_students(self.center.get_students_without_grades())
        else:
            self.print_students(self.center.get_students_without_courses())

    def report_menu(self):
        self.center.save_report()
        print(f"Звіт збережено у файл {REPORT_FILE}")

    def exit_program(self):
        self.is_running = False
        print("До побачення!")


if __name__ == "__main__":
    App().run()
