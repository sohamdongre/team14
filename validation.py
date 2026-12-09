from records import students


def minimum_seats(capacity, percent):
    # Round up: 50% of five seats requires three seats.
    return (capacity * percent + 99) // 100


def check_inputs(capacity, ids, quotas, method, draw, preferred):
    if type(capacity) != int or capacity < 0:
        return "Capacity must be a whole number of zero or more."
    if method not in ["First come", "Lottery"]:
        return "Choose First come or Lottery."
    departments = []
    for student_id in students:
        department = students[student_id][1]
        if department not in departments:
            departments.append(department)
    if preferred != "" and preferred not in departments:
        return "Unknown preferred department."
    seen = set()
    for student_id in ids:
        if student_id not in students or student_id in seen:
            return "Check for an unknown or repeated student ID."
        seen.add(student_id)
    if method == "Lottery":
        if len(draw) != len(students) or set(draw) != set(students):
            return "The draw must contain every roster ID exactly once."
    reserved = 0
    total_percent = 0
    for department in quotas:
        percent = quotas[department]
        if department not in departments or type(percent) != int or not 1 <= percent <= 100:
            return "Check the quota department and percentage."
        total_percent += percent
        reserved += minimum_seats(capacity, percent)
    if total_percent > 100 or reserved > capacity:
        return "The rounded quotas exceed the available seats."
    return ""
