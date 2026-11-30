"""
Student Academic Performance and Attendance Tracking System
Course: 2026CSAE100 - Computational Thinking and Programming
Bennett University

Records are stored in 'students.txt' as comma-separated lines:
    Name,ID,Attendance,Quiz1,Quiz2
"""

import os
import sys

FILE_NAME = "students.txt"
ATTENDANCE_THRESHOLD = 75.0
QUIZ_WEIGHT = 0.60
ATTENDANCE_WEIGHT = 0.40


# ---------------------------------------------------------------
# Input helpers (validation + exception handling)
# ---------------------------------------------------------------
def get_number(prompt, label="Marks"):
    """Keep asking until the user enters a number between 0 and 100."""
    while True:
        try:
            value = float(input(prompt).strip())
        except ValueError:
            print("Invalid numeric input!")
            continue
        if 0 <= value <= 100:
            return value
        print(f"{label} must be 0-100")


def get_text(prompt):
    """Keep asking until the user enters non-empty text (commas removed)."""
    while True:
        text = input(prompt).strip().replace(",", " ")
        if text:
            return text
        print("Input cannot be empty!")


# ---------------------------------------------------------------
# Calculation functions
# ---------------------------------------------------------------
def calculate_grade(avg):
    """Assign a letter grade from average quiz marks."""
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    else:
        return "F"


def check_status(attendance):
    """75% attendance (inclusive) is required to be eligible."""
    return "Eligible" if attendance >= ATTENDANCE_THRESHOLD else "DEFAULTER"


def build_record(name, sid, attendance, q1, q2):
    """Create a student dictionary with all computed fields."""
    avg = (q1 + q2) / 2
    return {
        "name": name,
        "id": sid,
        "attendance": attendance,
        "q1": q1,
        "q2": q2,
        "avg": avg,
        "grade": calculate_grade(avg),
        "status": check_status(attendance),
        "final_score": QUIZ_WEIGHT * avg + ATTENDANCE_WEIGHT * attendance,
    }


# ---------------------------------------------------------------
# File handling
# ---------------------------------------------------------------
def load_records():
    """Read all records from the text file into a list of dictionaries."""
    records = []
    if not os.path.exists(FILE_NAME):
        return records

    with open(FILE_NAME, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) != 5:
                continue  # skip corrupted lines
            try:
                name, sid = parts[0].strip(), parts[1].strip()
                att, q1, q2 = float(parts[2]), float(parts[3]), float(parts[4])
            except ValueError:
                continue
            records.append(build_record(name, sid, att, q1, q2))
    return records


def save_records(record):
    """Append a single record to the text file."""
    with open(FILE_NAME, "a") as f:
        f.write(f"{record['name']},{record['id']},{record['attendance']},"
                f"{record['q1']},{record['q2']}\n")


# ---------------------------------------------------------------
# Menu features
# ---------------------------------------------------------------
def add_student():
    print("\n--- ADD NEW STUDENT ---")
    name = get_text("Enter Student Name: ")

    existing_ids = [r["id"] for r in load_records()]
    while True:
        sid = get_text("Enter Enrollment ID: ")
        if sid in existing_ids:
            print("This Enrollment ID already exists! Try another.")
        else:
            break

    attendance = get_number("Enter Attendance % (0-100): ", "Attendance")
    q1 = get_number("Enter Quiz 1 Marks (0-100): ")
    q2 = get_number("Enter Quiz 2 Marks (0-100): ")

    record = build_record(name, sid, attendance, q1, q2)
    save_records(record)
    print(f"\n[SUCCESS] Record for {name} saved successfully!")


def view_all():
    records = load_records()
    if not records:
        print("\nNo records found.")
        return

    line = "=" * 70
    print("\n" + line)
    print(f"{'ID':<12}| {'NAME':<12}| {'ATTENDANCE':<11}| {'AVG MARKS':<10}| "
          f"{'GRADE':<6}| STATUS")
    print(line)
    for r in records:
        print(f"{r['id']:<12}| {r['name']:<12}| {r['attendance']:<6.1f} %   | "
              f"{r['avg']:<10.2f}| {r['grade']:<6}| {r['status']}")
    print(line)


def search_student():
    target = input("\nEnter Enrollment ID to search: ").strip()
    for r in load_records():
        if r["id"] == target:
            print("\n------ PERFORMANCE REPORT ------")
            print(f"Name            : {r['name']}")
            print(f"Enrollment ID   : {r['id']}")
            print(f"Attendance      : {r['attendance']:.1f}%")
            print(f"Quiz 1 / Quiz 2 : {r['q1']:.1f} / {r['q2']:.1f}")
            print(f"Average Marks   : {r['avg']:.2f}")
            print(f"Grade           : {r['grade']}")
            print(f"Final Score     : {r['final_score']:.2f} "
                  f"({int(QUIZ_WEIGHT * 100)}% quizzes + "
                  f"{int(ATTENDANCE_WEIGHT * 100)}% attendance)")
            print(f"Status          : {r['status']}")
            if r["status"] == "DEFAULTER":
                print("WARNING: Attendance is below the 75% requirement!")
            print("--------------------------------")
            return
    print("Not Found")


def defaulter_list():
    records = load_records()
    defaulters = [r for r in records if r["attendance"] < ATTENDANCE_THRESHOLD]

    print("\n--- ATTENDANCE DEFAULTER LIST (< 75%) ---")
    if not defaulters:
        print("No defaulters. All students meet the attendance criteria.")
        return
    for i, r in enumerate(defaulters, start=1):
        print(f"{i}. Name: {r['name']} | ID: {r['id']} | "
              f"Attendance: {r['attendance']:.1f}%")


def ranking_and_summary():
    """Computational feature: weighted ranking + class summary report."""
    records = load_records()
    if not records:
        print("\nNo records found.")
        return

    ranked = sorted(records, key=lambda r: r["final_score"], reverse=True)

    line = "=" * 62
    print("\n--- CLASS RANKING (60% Quizzes + 40% Attendance) ---")
    print(line)
    print(f"{'RANK':<6}| {'ID':<12}| {'NAME':<12}| {'FINAL SCORE':<12}| GRADE")
    print(line)
    for rank, r in enumerate(ranked, start=1):
        print(f"{rank:<6}| {r['id']:<12}| {r['name']:<12}| "
              f"{r['final_score']:<12.2f}| {r['grade']}")
    print(line)

    total = len(records)
    class_avg = sum(r["avg"] for r in records) / total
    avg_att = sum(r["attendance"] for r in records) / total
    low = [r for r in records if r["attendance"] < ATTENDANCE_THRESHOLD]

    print("\n--- CLASS SUMMARY ---")
    print(f"Total Students     : {total}")
    print(f"Class Average Marks: {class_avg:.2f}")
    print(f"Average Attendance : {avg_att:.1f}%")
    print(f"Topper             : {ranked[0]['name']} ({ranked[0]['final_score']:.2f})")
    print(f"Low-Attendance Warnings: {len(low)}")
    for r in low:
        print(f"   ! {r['name']} (ID {r['id']}) - {r['attendance']:.1f}%")


# ---------------------------------------------------------------
# Main menu loop
# ---------------------------------------------------------------
def show_menu():
    print("\n" + "=" * 40)
    print("  STUDENT PERFORMANCE & ATTENDANCE SYSTEM")
    print("=" * 40)
    print("1. Add Student Record")
    print("2. View All Student Records")
    print("3. Search Student by ID")
    print("4. View Defaulter List (< 75%)")
    print("5. Ranking & Class Summary")
    print("6. Exit")


def main():
    while True:
        show_menu()
        try:
            choice = int(input("\nEnter choice (1-6): ").strip())
        except ValueError:
            print("Invalid numeric input!")
            continue

        if choice == 1:
            add_student()
        elif choice == 2:
            view_all()
        elif choice == 3:
            search_student()
        elif choice == 4:
            defaulter_list()
        elif choice == 5:
            ranking_and_summary()
        elif choice == 6:
            print("\nThank you for using the system. Goodbye!")
            sys.exit()
        else:
            print("Please choose a number between 1 and 6.")


if __name__ == "__main__":
    main()
