from records import students
from priority import points, rank_students
from validation import check_inputs
from allocation import allocate


def show_result(capacity, ids, quotas, method, draw, preferred, release, browser):
    problem = check_inputs(capacity, ids, quotas, method, draw, preferred)
    if problem != "":
        print("ERROR", problem, sep="|")
        return
    ranked = rank_students(ids, preferred, method, draw)
    awards, waiting, held, report = allocate(ranked, capacity, quotas, release)
    if browser:
        print("TOTAL", len(awards), held, capacity - len(awards), sep="|")
    else:
        print("Seats awarded:", len(awards), "  Held:", held, "  Unused:", capacity - len(awards))
    for department in report:
        minimum, shortage = report[department]
        awarded = 0
        for student_id in awards:
            if students[student_id][1] == department:
                awarded += 1
        if browser:
            print("QUOTA", department, minimum, awarded, shortage, sep="|")
        else:
            print(department, "minimum:", minimum, "  Awarded:", awarded, "  Short by:", shortage)
    for student_id in ranked:
        name, department, years = students[student_id]
        booking, seniority, match = points(student_id, preferred)
        if student_id in awards:
            outcome = awards[student_id]
        else:
            outcome = "Waitlist " + str(waiting.index(student_id) + 1)
        reason = str(booking) + " booking + " + str(seniority) + " years + " + str(match) + " department"
        if browser:
            print("STUDENT", name, department, reason, outcome, sep="|")
        else:
            print(name, "-", reason, "->", outcome)


def main():
    print("pleasebeseated: 1 = JPL, 2 = spare seats, 3 = zero seats, 4 = 500-student tournament")
    choice = input().strip()
    # The optional browser sends the same inputs through these simple lines.
    if choice == "ROSTER":
        for student_id in students:
            name, department, years = students[student_id]
            print("ROSTER", student_id, name, department, sep="|")
        return
    if choice == "WEB":
        capacity = int(input())
        ids = input().split()
        preferred = input()
        method = input()
        draw = input().split()
        release = input() == "yes"
        quotas = {}
        number_of_quotas = int(input())
        for count in range(number_of_quotas):
            department = input()
            quotas[department] = int(input())
    elif choice == "4":
        capacity = 120
        ids = list(students)
        preferred = ""
        quotas = {"Economics": 25, "Data Science": 15}
        method = "First come"
        draw = []
        release = False
    else:
        if choice not in ["1", "2", "3"]:
            print("Run again and enter 1, 2, 3, or 4")
            return
        capacity = 4
        if choice == "2":
            capacity = 8
        elif choice == "3":
            capacity = 0
        ids = ["S002", "S001", "S003", "S004", "S005", "S006"]
        preferred = ""
        quotas = {"Economics": 50}
        method = "First come"
        draw = []
        release = False
    show_result(capacity, ids, quotas, method, draw, preferred, release, choice == "WEB")


if __name__ == "__main__":
    main()
