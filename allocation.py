from records import students
from validation import minimum_seats


def allocate(ranked, capacity, quotas, release):
    if not isinstance(capacity, int) or capacity < 0:
        raise ValueError("Capacity must be a non-negative integer.")
    if len(ranked) != len(set(ranked)):
        raise ValueError("Duplicate student IDs are not allowed.")
    if any(student_id not in students for student_id in ranked):
        raise KeyError("Student ID not found in records.")

    awards = {}
    held = 0
    report = {}
    # Pass 1: fill each department's minimum from the ranked list.
    for department in quotas:
        target = minimum_seats(capacity, quotas[department])
        filled = 0
        for student_id in ranked:
            if students[student_id][1] == department and filled < target:
                awards[student_id] = department + " quota"
                filled += 1
        shortage = target - filled
        report[department] = [target, shortage]
        if not release:
            held += shortage

    # Pass 2: every remaining applicant can compete for open seats.
    open_seats = capacity - len(awards) - held
    waiting = []
    for student_id in ranked:
        if student_id not in awards:
            if open_seats > 0:
                awards[student_id] = "Open seat"
                open_seats -= 1
            else:
                waiting.append(student_id)
    return awards, waiting, held, report
