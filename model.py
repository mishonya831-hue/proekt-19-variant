"""Предметная модель подсистемы «Учёт посещаемости» (Вариант 5)."""

from dataclasses import dataclass

VALID_STATUSES: frozenset[str] = frozenset({"present", "excused", "absent"})


@dataclass(frozen=True)
class AttendanceRecord:
    """Неизменяемая запись об отметке посещаемости студента на занятии."""

    student_id: int
    lesson_id: int
    status: str

    def __post_init__(self) -> None:
        if type(self.student_id) is not int or self.student_id <= 0:
            raise ValueError("student_id должен быть положительным целым числом")
        if type(self.lesson_id) is not int or self.lesson_id <= 0:
            raise ValueError("lesson_id должен быть положительным целым числом")
        if type(self.status) is not str or self.status not in VALID_STATUSES:
            raise ValueError(
                f"Недопустимый статус {self.status!r}; ожидается один из: {sorted(VALID_STATUSES)}"
            )


@dataclass(frozen=True)
class RiskItem:
    """Результат расчёта посещаемости для студента из группы риска."""

    student_id: int
    attendance_rate: float
    attended_lessons: int
    total_lessons: int

    def __post_init__(self) -> None:
        if type(self.student_id) is not int or self.student_id <= 0:
            raise ValueError("student_id должен быть положительным целым числом")
        if type(self.total_lessons) is not int or self.total_lessons <= 0:
            raise ValueError("total_lessons должен быть положительным целым числом")
        if type(self.attended_lessons) is not int or not (0 <= self.attended_lessons <= self.total_lessons):
            raise ValueError("attended_lessons должен быть в диапазоне [0, total_lessons]")
        if type(self.attendance_rate) not in (int, float) or isinstance(self.attendance_rate, bool):
            raise ValueError("attendance_rate должен быть числом в диапазоне [0.0, 1.0]")
        if not (0.0 <= float(self.attendance_rate) <= 1.0):
            raise ValueError("attendance_rate должен быть в диапазоне [0.0, 1.0]")
