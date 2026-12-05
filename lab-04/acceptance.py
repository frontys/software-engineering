"""Виконувана приймальна модель для варіанта 15: Облік денних резервів."""
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ReserveRequest:
    id: str
    role: str  # "student" | "admin"
    units: int = 1


@dataclass
class DayReserveLedger:
    daily_capacity: int = 5
    admin_quota: int = 1
    accepted: dict[str, ReserveRequest] = field(default_factory=dict)
    audit_log: list[str] = field(default_factory=list)

    def used_total(self) -> int:
        return sum(r.units for r in self.accepted.values())

    def used_by_students(self) -> int:
        return sum(r.units for r in self.accepted.values() if r.role == "student")

    def decide(self, req: ReserveRequest) -> str:
        """Повертає рішення без зміни журналу."""
        if self.daily_capacity <= 0 or self.admin_quota < 0 or self.admin_quota > self.daily_capacity:
            raise ValueError("Некоректні параметри денного ліміту або квоти.")
        if not isinstance(req.id, str) or not req.id.strip():
            return "invalid-id"
        if req.role not in ("student", "admin"):
            return "invalid-role"
        if isinstance(req.units, bool) or not isinstance(req.units, int) or req.units < 1:
            return "invalid-units"
        if req.id in self.accepted:
            return "duplicate-retry" if self.accepted[req.id] == req else "id-conflict"

        if self.used_total() + req.units > self.daily_capacity:
            return "daily-limit-reached"

        if req.role == "student":
            # Гарантована адмін-квота (якщо активна і ще не використана адміном)
            # зменшує доступний студентству ліміт на величину невикористаної квоти.
            used_by_admin = self.used_total() - self.used_by_students()
            reserved_for_admin = max(0, self.admin_quota - used_by_admin)
            available_for_students = self.daily_capacity - self.used_total() - reserved_for_admin
            if req.units > available_for_students:
                return "student-quota-exceeded"

        return "accepted"

    def submit(self, req: ReserveRequest) -> str:
        decision = self.decide(req)
        if decision == "accepted":
            self.accepted[req.id] = req
        self.audit_log.append(f"{req.id}:{req.role}:{req.units}->{decision}")
        return decision

    def cancel_admin_quota(self) -> None:
        """Скасування адміністративної квоти всередині дня (admin_quota -> 0)."""
        self.admin_quota = 0
        self.audit_log.append("SYSTEM:admin_quota_cancelled")


def scenarios():
    # Контрольний сценарій: 5 одиниць, 1 гарантована адміну, макс 4 студентству
    ledger = DayReserveLedger(daily_capacity=5, admin_quota=1)
    yield "T01", "R1", ledger.submit(ReserveRequest("G1", "guest", 1)), "invalid-role"
    yield "T02", "R1", ledger.submit(ReserveRequest("S0", "student", 0)), "invalid-units"

    # 4 звичайні заявки допустимі
    s1 = ReserveRequest("S1", "student", 1)
    yield "T03a", "R2,R3", ledger.submit(s1), "accepted"
    yield "T03b", "R2,R3", ledger.submit(ReserveRequest("S2", "student", 1)), "accepted"
    yield "T03c", "R2,R3", ledger.submit(ReserveRequest("S3", "student", 1)), "accepted"
    yield "T03d", "R2,R3", ledger.submit(ReserveRequest("S4", "student", 1)), "accepted"

    # 5-та звичайна відхилена через гарантовану адмін-квоту
    yield "T04", "R2", ledger.submit(ReserveRequest("S5", "student", 1)), "student-quota-exceeded"

    # Адміністративна заявка допустима
    yield "T05", "R3", ledger.submit(ReserveRequest("A1", "admin", 1)), "accepted"

    # Подальша адміністративна при 5/5 відхилена
    yield "T06", "R3", ledger.submit(ReserveRequest("A2", "admin", 1)), "daily-limit-reached"

    # Повтор і конфлікт ID
    yield "T07", "R4", ledger.submit(s1), "duplicate-retry"
    yield "T08", "R4", ledger.submit(ReserveRequest("S1", "student", 2)), "id-conflict"
    yield "T09", "R4", len(ledger.accepted), 5

    # Обов'язковий експеримент: скасування адміністративної квоти всередині дня
    exp_ledger = DayReserveLedger(daily_capacity=5, admin_quota=1)
    for i in range(1, 5):
        assert exp_ledger.submit(ReserveRequest(f"S{i}", "student", 1)) == "accepted"

    # До скасування 5-та студентська відхилена
    yield "T10", "R5", exp_ledger.submit(ReserveRequest("S5", "student", 1)), "student-quota-exceeded"

    # Скасування квоти всередині дня: 5-та студентська стає допустимою, 6-та відхилена
    exp_ledger.cancel_admin_quota()
    yield "T11a", "R5", exp_ledger.submit(ReserveRequest("S5", "student", 1)), "accepted"
    yield "T11b", "R5", exp_ledger.submit(ReserveRequest("S6", "student", 1)), "daily-limit-reached"
    yield "T12", "R6", len(ledger.audit_log) >= 10, True


def trace(requirements: set[str], tests: list[tuple[str, str, object, object]]) -> dict[str, list[str]]:
    edges: dict[str, set[str]] = defaultdict(set)
    for test_id, targets, *_ in tests:
        for key in targets.split(","):
            if key not in requirements:
                raise ValueError(f"{test_id}: невідома вимога {key}")
            edges[key].add(test_id)
    return {r: sorted(edges[r]) for r in sorted(requirements)}


if __name__ == "__main__":
    cases = list(scenarios())
    for test_id, req, got, expected in cases:
        print(f"{test_id} | {req} | {got} | {expected}")
        assert got == expected, f"{test_id}: очікувалось {expected!r}, отримано {got!r}"
    coverage = trace({"R1", "R2", "R3", "R4", "R5", "R6"}, cases)
    assert all(coverage.values()), "Не всі вимоги покрито тестами"
    print("Trace:", coverage)
    print("усі приймальні перевірки пройдено")
