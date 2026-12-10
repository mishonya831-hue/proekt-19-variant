"""Автоматические тесты подсистемы учёта посещаемости (Вариант 5)."""

import unittest
from dataclasses import FrozenInstanceError
from model import AttendanceRecord, RiskItem
from rules import find_at_risk_functional, find_at_risk_imperative
from service import AttendanceService
from sources import CsvTextSource, MemorySource


def build_reference_records() -> tuple[AttendanceRecord, ...]:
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


REFERENCE_CSV = """student_id,lesson_id,status
101,1,present
101,2,present
101,3,excused
101,4,absent
102,1,absent
102,2,excused
103,1,present
103,2,absent
104,1,absent
104,2,absent
"""


class TestAttendanceSubsystem(unittest.TestCase):
    def test_01_normal_calculation_matches_manual(self) -> None:
        records = build_reference_records()
        expected = [
            RiskItem(student_id=104, attendance_rate=0.0, attended_lessons=0, total_lessons=2),
            RiskItem(student_id=102, attendance_rate=0.5, attended_lessons=1, total_lessons=2),
            RiskItem(student_id=103, attendance_rate=0.5, attended_lessons=1, total_lessons=2),
        ]
        self.assertEqual(find_at_risk_imperative(records, min_rate=0.75), expected)
        self.assertEqual(find_at_risk_functional(records, min_rate=0.75), expected)

    def test_02_empty_collection_returns_empty_without_error(self) -> None:
        self.assertEqual(find_at_risk_imperative((), min_rate=0.75), [])
        self.assertEqual(find_at_risk_functional([], min_rate=0.75), [])

    def test_03_excused_policy_counts_as_attended(self) -> None:
        records = (
            AttendanceRecord(1, 1, "excused"),
            AttendanceRecord(1, 2, "excused"),
            AttendanceRecord(2, 1, "excused"),
            AttendanceRecord(2, 2, "absent"),
        )
        expected = [RiskItem(student_id=2, attendance_rate=0.5, attended_lessons=1, total_lessons=2)]
        self.assertEqual(find_at_risk_imperative(records, min_rate=0.75), expected)
        self.assertEqual(find_at_risk_functional(records, min_rate=0.75), expected)

    def test_04_boundary_value_strictly_less_than_min_rate(self) -> None:
        records = (
            AttendanceRecord(10, 1, "present"),
            AttendanceRecord(10, 2, "present"),
            AttendanceRecord(10, 3, "present"),
            AttendanceRecord(10, 4, "absent"),
        )
        self.assertEqual(find_at_risk_imperative(records, min_rate=0.75), [])
        self.assertEqual(find_at_risk_functional(records, min_rate=0.75), [])

        just_above = find_at_risk_imperative(records, min_rate=0.7501)
        self.assertEqual(len(just_above), 1)
        self.assertEqual(just_above[0].student_id, 10)

    def test_05_equal_rates_sorted_by_student_id(self) -> None:
        records = (
            AttendanceRecord(50, 1, "present"),
            AttendanceRecord(50, 2, "absent"),
            AttendanceRecord(12, 1, "excused"),
            AttendanceRecord(12, 2, "absent"),
            AttendanceRecord(30, 1, "present"),
            AttendanceRecord(30, 2, "absent"),
        )
        result = find_at_risk_functional(records, min_rate=0.8)
        self.assertEqual([item.student_id for item in result], [12, 30, 50])

    def test_06_invalid_model_values_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            AttendanceRecord(0, 1, "present")
        with self.assertRaises(ValueError):
            AttendanceRecord(1, -5, "present")
        with self.assertRaises(ValueError):
            AttendanceRecord(1, 1, "late")

    def test_07_invalid_min_rate_raises_value_error(self) -> None:
        records = build_reference_records()
        for bad_threshold in (-0.01, 1.01, "0.75", True):
            with self.assertRaises(ValueError):
                find_at_risk_imperative(records, min_rate=bad_threshold)  # type: ignore[arg-type]
            with self.assertRaises(ValueError):
                find_at_risk_functional(records, min_rate=bad_threshold)  # type: ignore[arg-type]

    def test_08_duplicate_student_lesson_pair_raises_value_error(self) -> None:
        duplicate_records = (
            AttendanceRecord(1, 10, "present"),
            AttendanceRecord(1, 10, "absent"),
        )
        with self.assertRaises(ValueError):
            find_at_risk_imperative(duplicate_records)
        with self.assertRaises(ValueError):
            find_at_risk_functional(duplicate_records)

    def test_09_input_collection_and_objects_remain_unchanged(self) -> None:
        original_list = list(build_reference_records())
        snapshot_before = list(original_list)

        _ = find_at_risk_imperative(original_list, min_rate=0.75)
        _ = find_at_risk_functional(original_list, min_rate=0.75)

        self.assertEqual(original_list, snapshot_before)
        with self.assertRaises(FrozenInstanceError):
            original_list[0].status = "absent"  # type: ignore[misc]

    def test_10_imperative_and_functional_equivalence(self) -> None:
        datasets = [
            (),
            build_reference_records(),
            (
                AttendanceRecord(7, 1, "present"),
                AttendanceRecord(7, 2, "present"),
                AttendanceRecord(8, 1, "absent"),
            ),
        ]
        for dataset in datasets:
            for threshold in (0.0, 0.5, 0.75, 1.0):
                imp = find_at_risk_imperative(dataset, min_rate=threshold)
                func = find_at_risk_functional(dataset, min_rate=threshold)
                self.assertEqual(imp, func)

    def test_11_sources_and_service_integration_produce_identical_results(self) -> None:
        mem_source = MemorySource(build_reference_records())
        csv_source = CsvTextSource(REFERENCE_CSV)

        self.assertEqual(mem_source.load(), csv_source.load())

        combinations = [
            AttendanceService(mem_source, find_at_risk_imperative).get_at_risk(0.75),
            AttendanceService(mem_source, find_at_risk_functional).get_at_risk(0.75),
            AttendanceService(csv_source, find_at_risk_imperative).get_at_risk(0.75),
            AttendanceService(csv_source, find_at_risk_functional).get_at_risk(0.75),
        ]
        for result in combinations[1:]:
            self.assertEqual(result, combinations[0])

    def test_12_malformed_csv_raises_value_error(self) -> None:
        bad_csv_samples = [
            "",
            "id,lesson,status\n1,1,present\n",
            "student_id,lesson_id,status\n1,1\n",
            "student_id,lesson_id,status\nabc,1,present\n",
            "student_id,lesson_id,status\n1,1,unknown\n",
            "student_id,lesson_id,status\n1,1,present,extra\n",
        ]
        for bad_csv in bad_csv_samples:
            with self.assertRaises(ValueError):
                CsvTextSource(bad_csv).load()


if __name__ == "__main__":
    unittest.main()
