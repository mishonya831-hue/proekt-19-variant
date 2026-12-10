"""CLI-точка входа и демонстрация подсистемы учёта посещаемости (Вариант 5)."""

import argparse
import sys
from pathlib import Path
from model import AttendanceRecord, RiskItem
from rules import find_at_risk_functional, find_at_risk_imperative
from service import AttendanceService
from sources import CsvFileSource, MemorySource

RULES = {
    "imperative": find_at_risk_imperative,
    "functional": find_at_risk_functional,
}


def sample_records() -> tuple[AttendanceRecord, ...]:
    """Синтетический набор из 10 записей (граница 0.75, равенство 0.50, уважительные пропуски)."""
    return (
        AttendanceRecord(101, 1, "present"),
        AttendanceRecord(101, 2, "present"),
        AttendanceRecord(101, 3, "excused"),
        AttendanceRecord(101, 4, "absent"),
        AttendanceRecord(102, 1, "absent"),
        AttendanceRecord(102, 2, "excused"),
        AttendanceRecord(103, 1, "present"),
        AttendanceRecord(103, 2, "absent"),
        AttendanceRecord(104, 1, "absent"),
        AttendanceRecord(104, 2, "absent"),
    )


def format_report(items: list[RiskItem]) -> str:
    if not items:
        return "Студенты в группе риска не обнаружены."
    lines = ["Список группы риска (сортировка: attendance_rate ASC, student_id ASC):"]
    for item in items:
        lines.append(
            f"  - Студент ID={item.student_id}: "
            f"{item.attended_lessons}/{item.total_lessons} ({item.attendance_rate * 100:.1f}%)"
        )
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Подсистема учёта посещаемости и отбора группы риска (Вариант 5)."
    )
    parser.add_argument("--source", choices=("memory", "csv"), default="memory")
    parser.add_argument("--file", type=Path, default=Path("data/attendance.csv"))
    parser.add_argument("--rule", choices=("imperative", "functional"), default="imperative")
    parser.add_argument("--min-rate", type=float, default=0.75)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        source = (
            MemorySource(sample_records())
            if args.source == "memory"
            else CsvFileSource(args.file)
        )
        service = AttendanceService(source=source, rule=RULES[args.rule])
        at_risk = service.get_at_risk(min_rate=args.min_rate)
    except (OSError, ValueError, TypeError) as exc:
        print(f"Ошибка выполнения: {exc}", file=sys.stderr)
        return 1

    print(f"Источник: {args.source} | Правило: {args.rule} | Порог: {args.min_rate:.2f}")
    print(format_report(at_risk))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
