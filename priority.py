from records import students, history


def points(student_id, preferred):
    name, department, years = students[student_id]
    booking = 5
    for outcome in history[student_id]:
        if outcome == "no_show":
            booking = booking - 2
        elif outcome == "late_cancel":
            booking = booking - 1
    booking = max(0, booking)
    experience = min(years, 4)
    match = 0
    if preferred == department:
        match = 2
    return booking, experience, match


def rank_students(ids, preferred, method, draw):
    scores = {}
    for student_id in ids:
        booking, years, match = points(student_id, preferred)
        scores[student_id] = booking + years + match

    # Start with the order that should win a tie.
    starting_order = ids
    if method == "Lottery":
        starting_order = draw

    ranked = []
    for student_id in starting_order:
        if student_id in ids:
            # Insertion sort: pass lower scores, but never pass an equal score.
            position = len(ranked)
            while position > 0 and scores[student_id] > scores[ranked[position - 1]]:
                position = position - 1
            ranked.insert(position, student_id)
    return ranked
