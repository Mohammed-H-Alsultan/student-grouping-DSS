from dataclasses import dataclass
from typing import Tuple


@dataclass
class Student:
    name: str
    student_id: str
    final_grade: str
    project_marks: float
    attendance: float
    gender: str


    def grade(self) -> float:
        g = self.final_grade.strip()
        if g.replace('.', '', 1).isdigit():
            return float(g)
        mapping = {
            "A+": 100,
            "A": 94,
            "B+": 89,
            "B": 84,
            "C+": 79,
            "C": 74,
            "D+": 69,
            "D": 64,
            "F": 50,
        }
        return mapping.get(g.upper(), 0)

    def feature(self) -> Tuple[float, float, float, str]:
        grades = self.grade() / 100.0
        mark = self.project_marks / 100.0
        attendance = self.attendance / 100.0
        gender = self.gender.strip().lower()
        return grades, mark, attendance, gender
