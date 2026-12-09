# Fictional records for one term. A new student has completed zero years.
students = {
    "A": ["Asha", "Economics", 0],
    "B": ["Bala", "Economics", 3],
    "C": ["Charu", "History", 3],
    "D": ["Diya", "Economics", 3],
    "E": ["Eshan", "Economics", 2],
    "F": ["Fiza", "History", 0]
}

# One final outcome per previous booking. An empty list means no history.
history = {
    "A": ["attended"], "B": ["no_show", "late_cancel"],
    "C": ["early_cancel", "attended"], "D": ["excused"],
    "E": ["late_cancel", "early_cancel"], "F": []
}
