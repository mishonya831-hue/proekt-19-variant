from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Candidate:
    """Кандидат на практику: ID, имя и набор навыков."""

    candidate_id: int
    name: str
    skills: tuple[str, ...]

    def __post_init__(self) -> None:
        if type(self.candidate_id) is not int or self.candidate_id <= 0:
            raise ValueError("ID кандидата должен быть положительным числом")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Имя кандидата не задано")
        if not isinstance(self.skills, tuple):
            raise ValueError("Навыки должны храниться в tuple")
        if any(not isinstance(skill, str) or not skill.strip()
               for skill in self.skills):
            raise ValueError("Каждый навык должен быть непустой строкой")
        if len(set(self.skills)) != len(self.skills):
            raise ValueError("Навыки кандидата не должны повторяться")


@dataclass(frozen=True)
class PracticePlace:
    """Место практики: ID, название, требования и количество квот."""

    place_id: int
    title: str
    required_skills: tuple[str, ...]
    quota: int

    def __post_init__(self) -> None:
        if type(self.place_id) is not int or self.place_id <= 0:
            raise ValueError("ID места должен быть положительным числом")
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Название места не задано")
        if not isinstance(self.required_skills, tuple):
            raise ValueError("Требования должны храниться в tuple")
        if any(not isinstance(skill, str) or not skill.strip()
               for skill in self.required_skills):
            raise ValueError("Требования должны быть непустыми строками")
        if len(set(self.required_skills)) != len(self.required_skills):
            raise ValueError("Требования не должны повторяться")
        if type(self.quota) is not int or self.quota < 0:
            raise ValueError("Квота должна быть целым числом не меньше 0")


def compatibility(candidate: Candidate,
                  place: PracticePlace) -> float:
    """
    Чистая функция совместимости.
    Возвращает долю совпавших требований от 0 до 1.
    Если требований нет, совместимость равна 1.
    """
    if not place.required_skills:
        return 1.0

    candidate_skills = set(candidate.skills)
    matched = sum(skill in candidate_skills
                  for skill in place.required_skills)
    return matched / len(place.required_skills)


def strict_policy(score: float) -> bool:
    """Стратегия 1: кандидат должен владеть всеми требуемыми навыками."""
    return score == 1.0


def flexible_policy(score: float) -> bool:
    """Стратегия 2: достаточно совпадения не менее 60% навыков."""
    return score >= 0.6


Policy = Callable[[float], bool]


def distribute(candidates: tuple[Candidate, ...],
               places: tuple[PracticePlace, ...],
               policy: Policy) -> tuple[list[tuple[int, str, int, str, float]],
                                        list[Candidate]]:
    """
    Чистое ядро распределения.

    Возвращает:
    1) назначения (ID студента, имя, ID места, название, совместимость);
    2) кандидатов, которым не досталось место.

    При конкуренции за квоту выше ставится кандидат с большей
    совместимостью. При равенстве — кандидат с меньшим ID.
    Каждый кандидат получает не более одного места.
    """
    candidate_ids = [candidate.candidate_id for candidate in candidates]
    place_ids = [place.place_id for place in places]

    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Обнаружены повторяющиеся ID кандидатов")
    if len(place_ids) != len(set(place_ids)):
        raise ValueError("Обнаружены повторяющиеся ID мест")

    remaining = {place.place_id: place.quota for place in places}
    assignments = []
    assigned_ids = set()

    # Сначала рассматриваем места в порядке ID, затем кандидатов по
    # совместимости. Это делает результат повторяемым.
    for place in sorted(places, key=lambda item: item.place_id):
        possible = []
        for candidate in candidates:
            if candidate.candidate_id in assigned_ids:
                continue
            score = compatibility(candidate, place)
            if policy(score):
                possible.append((candidate, score))

        possible.sort(key=lambda item: (-item[1],
                                        item[0].candidate_id))

        for candidate, score in possible[:remaining[place.place_id]]:
            assignments.append((
                candidate.candidate_id,
                candidate.name,
                place.place_id,
                place.title,
                score
            ))
            assigned_ids.add(candidate.candidate_id)
            remaining[place.place_id] -= 1

    unassigned = tuple(
        candidate for candidate in candidates
        if candidate.candidate_id not in assigned_ids
    )
    return assignments, list(unassigned)


def run_tests() -> None:
    """Набор учебных проверок."""
    c1 = Candidate(1, "Алия", ("Python", "SQL", "Excel"))
    c2 = Candidate(2, "Дамир", ("Python", "HTML"))
    c3 = Candidate(3, "Мадина", ("Excel",))
    p1 = PracticePlace(1, "IT-отдел", ("Python", "SQL"), 2)
    p2 = PracticePlace(2, "Аналитический отдел", ("Excel",), 1)

    # 1. Полное совпадение навыков.
    assert compatibility(c1, p1) == 1.0

    # 2. Частичное совпадение.
    assert compatibility(c2, p1) == 0.5

    # 3. Пустые требования места.
    empty_requirements = PracticePlace(3, "Общее место", (), 1)
    assert compatibility(c1, empty_requirements) == 1.0

    # 4. Строгая политика принимает только полное совпадение.
    assert strict_policy(1.0) is True
    assert strict_policy(0.99) is False

    # 5. Гибкая политика принимает совпадение от 60%.
    assert flexible_policy(0.6) is True
    assert flexible_policy(0.5) is False

    # 6. Конкуренция: при одной квоте выбирается лучший кандидат.
    one_quota = (PracticePlace(4, "Стажировка", ("Python", "SQL"), 1),)
    competition_result, _ = distribute((c1, c2), one_quota, flexible_policy)
    assert len(competition_result) == 1
    assert competition_result[0][0] == 1

    # 7. Кандидат не может получить два места.
    two_places = (
        PracticePlace(5, "Место A", ("Python",), 2),
        PracticePlace(6, "Место B", ("Excel",), 2)
    )
    two_result, _ = distribute((c1,), two_places, flexible_policy)
    assert len(two_result) == 1

    # 8. Нулевые квоты не дают назначений.
    zero_quota = (PracticePlace(7, "Нет мест", ("Python",), 0),)
    zero_result, zero_unassigned = distribute((c1,), zero_quota,
                                               flexible_policy)
    assert zero_result == []
    assert zero_unassigned == [c1]

    # 9. Повторяющиеся ID кандидатов запрещены.
    try:
        distribute((c1, c1), (p1,), flexible_policy)
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка повторяющегося ID")

    # 10. Некорректная модель не создается.
    try:
        Candidate(0, "Ошибка", ("Python",))
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка некорректного ID")

    # 11. Входные коллекции не изменяются.
    original_candidates = (c1, c2, c3)
    original_places = (p1, p2)
    distribute(original_candidates, original_places, flexible_policy)
    assert original_candidates == (c1, c2, c3)
    assert original_places == (p1, p2)

    # 12. Повторный вызов дает тот же результат.
    first = distribute(original_candidates, original_places,
                       flexible_policy)
    second = distribute(original_candidates, original_places,
                        flexible_policy)
    assert first == second


def show_result(title: str,
                result: tuple[list[tuple[int, str, int, str, float]],
                              list[Candidate]]) -> None:
    """Процедурный вывод результата."""
    assignments, unassigned = result
    print("\n" + title)
    print("-" * len(title))

    if assignments:
        print("Назначения:")
        for candidate_id, name, place_id, place_title, score in assignments:
            print(
                f"Студент {candidate_id} — {name} -> "
                f"{place_title} (место {place_id}), "
                f"совместимость: {score * 100:.0f}%"
            )
    else:
        print("Подходящих назначений нет.")

    if unassigned:
        print("Не распределены:")
        for candidate in unassigned:
            print(f"{candidate.candidate_id} — {candidate.name}")
    else:
        print("Нераспределенных студентов нет.")


def main() -> None:
    run_tests()
    print("Все 12 тестов успешно пройдены.")

    candidates = (
        Candidate(101, "Алия", ("Python", "SQL", "Linux", "Excel")),
        Candidate(102, "Дамир", ("Python", "SQL", "HTML")),
        Candidate(103, "Мадина", ("Excel", "SQL")),
        Candidate(104, "Арман", ("C++", "Python")),
        Candidate(105, "Диана", ("Excel", "Power BI"))
    )

    places = (
        PracticePlace(1, "IT-отдел", ("Python", "SQL", "Linux"), 2),
        PracticePlace(2, "Отдел аналитики", ("Excel", "Power BI"), 1),
        PracticePlace(3, "Отдел разработки", ("C++", "Python"), 1)
    )

    show_result(
        "Стратегия 1 — строгий отбор (100% совпадение)",
        distribute(candidates, places, strict_policy)
    )
    show_result(
        "Стратегия 2 — гибкий отбор (от 60% совпадения)",
        distribute(candidates, places, flexible_policy)
    )


if __name__ == "__main__":
    main()