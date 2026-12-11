#Valencia Williams 
#CIS261 
#WK10 VIBE Coding

"""Student Grade Calculator using a list of student-record dictionaries."""

import math
from pathlib import Path
from typing import TypedDict

DATA_FILE = Path("student_grades.txt")


class StudentRecord(TypedDict):
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


def calculate_grade(average: float) -> str:
    """Return a letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_student(name: str, student_id: str, scores: list[float]) -> StudentRecord:
    """Create a record and calculate its average and letter grade."""
    average = sum(scores) / 3
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def load_students() -> list[StudentRecord]:
    """Load valid records from the pipe-delimited data file."""
    students: list[StudentRecord] = []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                try:
                    if len(fields) != 7:
                        raise ValueError("expected seven fields")
                    name, student_id = fields[:2]
                    scores = [float(value) for value in fields[2:5]]
                    if not name or not student_id:
                        raise ValueError("name and ID cannot be empty")
                    if not all(math.isfinite(score) and 0 <= score <= 100 for score in scores):
                        raise ValueError("scores must be finite values from 0 to 100")
                    student = make_student(name, student_id, scores)
                    if not math.isclose(float(fields[5]), student["average"], abs_tol=0.01):
                        raise ValueError("saved average does not match test scores")
                    if fields[6] != student["grade"]:
                        raise ValueError("saved grade does not match the average")
                    students.append(student)
                except ValueError as error:
                    print(f"Skipping invalid record on line {line_number}: {error}.")
    except FileNotFoundError:
        pass
    except OSError as error:
        print(f"Could not read {DATA_FILE}: {error}")
    return students


def save_students(students: list[StudentRecord]) -> bool:
    """Save every student using the required pipe-delimited format."""
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save records to {DATA_FILE}: {error}")
        return False
    return True


def prompt_text(prompt: str) -> str | None:
    """Return non-empty text, or None when the user types ESC."""
    while True:
        value = input(prompt).strip()
        if value.casefold() == "esc":
            return None
        if not value:
            print("This field cannot be empty.")
        elif "|" in value or "\n" in value:
            print("The | character cannot be used in this field.")
        else:
            return value


def prompt_score(test_number: int) -> float | None:
    """Prompt for a valid score, or return None when the user types ESC."""
    while True:
        value = input(f"Enter Test {test_number} score (0-100): ").strip()
        if value.casefold() == "esc":
            return None
        try:
            score = float(value)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Score must be a number from 0 to 100.")
            continue
        return score


def add_student(students: list[StudentRecord]) -> bool:
    """Prompt for and add a student; return False if exit was requested."""
    print("\nAdd Student (type ESC at any prompt to exit)")
    name = prompt_text("Student name: ")
    if name is None:
        return False
    student_id = prompt_text("Student ID: ")
    if student_id is None:
        return False

    scores: list[float] = []
    for test_number in range(1, 4):
        score = prompt_score(test_number)
        if score is None:
            return False
        scores.append(score)

    student = make_student(name, student_id, scores)
    students.append(student)
    print(
        f"Added {student['name']}: average {student['average']:.2f}, "
        f"grade {student['grade']}."
    )
    if save_students(students):
        print(f"Records saved to {DATA_FILE}.")
    return True


def display_students(students: list[StudentRecord]) -> None:
    """Print student records in a formatted table."""
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    widths = (20, 12, 8, 8, 8, 8, 5)
    print()
    print(" ".join(header[:width].ljust(width) for header, width in zip(headers, widths)))
    print(" ".join("-" * width for width in widths))
    for student in students:
        values = (
            student["name"][:widths[0]],
            student["id"][:widths[1]],
            f"{student['test1']:.2f}",
            f"{student['test2']:.2f}",
            f"{student['test3']:.2f}",
            f"{student['average']:.2f}",
            student["grade"],
        )
        print(" ".join(value.ljust(width) for value, width in zip(values, widths)))


def display_statistics(students: list[StudentRecord]) -> None:
    """Print high, low, and class average scores."""
    if not students:
        print("\nNo student records available for statistics.")
        return

    highest = max(student["average"] for student in students)
    lowest = min(student["average"] for student in students)
    class_average = sum(student["average"] for student in students) / len(students)
    highest_names = ", ".join(
        student["name"] for student in students if student["average"] == highest
    )
    lowest_names = ", ".join(
        student["name"] for student in students if student["average"] == lowest
    )
    print(f"\nHighest average: {highest:.2f} ({highest_names})")
    print(f"Lowest average:  {lowest:.2f} ({lowest_names})")
    print(f"Class average:   {class_average:.2f}")


def search_students(students: list[StudentRecord]) -> None:
    """Display records whose names contain a case-insensitive search term."""
    query = prompt_text("\nSearch name (type ESC to exit): ")
    if query is None:
        return
    matches = [
        student for student in students if query.casefold() in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student found matching {query!r}.")


def main() -> None:
    """Load existing data and run the menu until the user exits."""
    students = load_students()
    print(f"Loaded {len(students)} student record(s) from {DATA_FILE}.")

    while True:
        print(
            "\nStudent Grade Calculator"
            "\n1. Add a student"
            "\n2. Display all students"
            "\n3. Display class statistics"
            "\n4. Search students by name"
            "\n5. Save records"
            "\nType ESC to save and exit"
        )
        choice = input("Choose 1-5, or type 'esc' and press Enter to save and exit: ")
        choice = choice.strip().casefold()

        if choice == "esc":
            pass # Fall through to save and exit.
        elif choice == "1":
            if add_student (students) is not False:
                continue    
        elif choice == "2":
            display_students(students)
            input("\nPress Enter to return to the menu...")
            continue
        elif choice == "3":
            display_statistics(students)
            input("\nPress Enter to return to the menu...")
            continue
        elif choice == "4":
            search_students(students)
            continue
        elif choice == "5":
            if save_students(students):
                print(f"Records saved to {DATA_FILE}.")
        else:
            print("Invalid option. Choose 1-5 or type 'esc'.")
            continue
        if save_students(students):
            print("Goodbye!")
            return
        print("could not save records. Returning to the menu so you can retry.")


if __name__ == "__main__":
    main()
