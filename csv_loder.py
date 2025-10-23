import csv, re
from student import Student

def find_col(row: dict, *patterns) -> str | None:
    for key in row.keys():
        for p in patterns:
            if re.search(p, key, re.IGNORECASE):
                return key
    return None

def load_students_csv(path: str) -> list[Student]:
    out: list[Student] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        first = next(reader, None)
        if first is None:
            return []

        name_col     = find_col(first, r"name")
        id_col       = find_col(first, r"\bid\b", r"student\s*id")
        grade_col    = find_col(first, r"grade")
        project_col  = find_col(first, r"project")
        attend_col   = find_col(first, r"attend")
        gender_col   = find_col(first, r"gender", r"sex")

        rows = [first] + list(reader)
        for row in rows:
            out.append(Student(
                name=row.get(name_col, "").strip(),
                student_id=row.get(id_col, "").strip(),
                final_grade=row.get(grade_col, "F").strip(),
                project_marks=float(row.get(project_col, 0) or 0),
                attendance=float(row.get(attend_col, 0) or 0),
                gender=row.get(gender_col, "").strip() or "unspecified",
            ))
    return out
