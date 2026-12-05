"""Лабораторна робота 1. Варіант 15: Кодування довжин серій (RLE)."""


def rle_encode(text: str) -> list[tuple[str, int]]:
    """Закодувати рядок як список пар (символ, довжина серії).

    Передумови:
        - text має бути екземпляром str (допускається порожній рядок "").
    Постумови:
        - Повертається list[tuple[str, int]], де кожен символ має довжину 1,
          а кожна довжина серії >= 1.
        - Сусідні пари у списку мають різні символи.
        - Сума всіх довжин серій дорівнює len(text).
        - rle_decode(rle_encode(text)) == text.
    """
    if not isinstance(text, str):
        raise TypeError("Вхідний аргумент text має бути рядком (str).")
    if text == "":
        return []

    result: list[tuple[str, int]] = []
    current_char = text[0]
    count = 1

    for ch in text[1:]:
        if ch == current_char:
            count += 1
        else:
            result.append((current_char, count))
            current_char = ch
            count = 1

    result.append((current_char, count))
    return result


def rle_decode(pairs: list[tuple[str, int]]) -> str:
    """Декодувати список пар (символ, довжина серії) назад у рядок.

    Передумови:
        - pairs має бути списком (list) кортежів (ch, count) довжини 2.
        - ch має бути рядком довжини 1, count — цілим числом >= 1 (не bool).
    Постумови:
        - Повертається рядок str довжиною, що дорівнює сумі всіх count.
        - Для порожнього списку [] повертається "".
    """
    if not isinstance(pairs, list):
        raise TypeError("Вхідний аргумент pairs має бути списком (list).")

    parts: list[str] = []
    for item in pairs:
        if not isinstance(item, tuple) or len(item) != 2:
            raise ValueError("Кожен елемент pairs має бути кортежем (символ, довжина).")
        ch, count = item
        if not isinstance(ch, str) or len(ch) != 1:
            raise ValueError("Перший елемент пари має бути одним символом (str довжини 1).")
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError("Довжина серії має бути цілим числом >= 1.")
        parts.append(ch * count)

    return "".join(parts)


def rle_encode_counted(text: str) -> tuple[list[tuple[str, int]], int]:
    """Варіант rle_encode з підрахунком кроків (перевірок умов та операцій циклу)."""
    steps = 1  # перевірка isinstance
    if not isinstance(text, str):
        raise TypeError("Вхідний аргумент text має бути рядком (str).")

    steps += 1  # перевірка text == ""
    if text == "":
        return [], steps

    result: list[tuple[str, int]] = []
    current_char = text[0]
    count = 1
    steps += 1  # ініціалізація першої серії

    for ch in text[1:]:
        steps += 1  # ітерація циклу та порівняння ch == current_char
        if ch == current_char:
            count += 1
        else:
            result.append((current_char, count))
            current_char = ch
            count = 1

    result.append((current_char, count))
    steps += 1  # фіксація останньої серії
    return result, steps


def _run_tests() -> None:
    # 1. Контрольний приклад з варіанта
    assert rle_encode("AAABCCDDDD") == [("A", 3), ("B", 1), ("C", 2), ("D", 4)]
    # 2. Порожній рядок (граничний)
    assert rle_encode("") == []
    assert rle_decode([]) == ""
    # 3. Один символ (граничний)
    assert rle_encode("A") == [("A", 1)]
    assert rle_decode([("A", 1)]) == "A"
    # 4. Усі символи однакові
    assert rle_encode("ZZZZZ") == [("Z", 5)]
    # 5. Усі символи різні (немає повторів)
    assert rle_encode("ABCD") == [("A", 1), ("B", 1), ("C", 1), ("D", 1)]
    # 6. Чергування символів
    assert rle_encode("ABABAB") == [
        ("A", 1), ("B", 1), ("A", 1), ("B", 1), ("A", 1), ("B", 1)
    ]
    # 7. Повторне з'явлення того самого символу після іншого (не склеюються)
    assert rle_encode("AABAA") == [("A", 2), ("B", 1), ("A", 2)]
    # 8. Цифри, пробіли та спецсимволи
    assert rle_encode("11  !!") == [("1", 2), (" ", 2), ("!", 2)]
    # 9. Кирилиця та регістр літер (чутливість до регістру)
    assert rle_encode("ааААб") == [("а", 2), ("А", 2), ("б", 1)]
    # 10. Зворотність: декодування закодованого рядка
    sample = "ПППППЗЗ-26-1ддд!!!"
    assert rle_decode(rle_encode(sample)) == sample
    # 11. Декодування контрольного прикладу
    assert rle_decode([("A", 3), ("B", 1), ("C", 2), ("D", 4)]) == "AAABCCDDDD"

    # 12–16. Недопустимий вхід для rle_encode та rle_decode
    for bad_text in (None, 123, ["A", "A"], b"AAA"):
        try:
            rle_encode(bad_text)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:
            raise AssertionError(f"Очікувався TypeError для {bad_text!r}")

    try:
        rle_decode(None)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("Очікувався TypeError для None у rle_decode")

    for bad_pairs in (
        [("A", 0)],
        [("A", -2)],
        [("A", True)],
        [("AB", 2)],
        [("", 1)],
        [("A",)],
    ):
        try:
            rle_decode(bad_pairs)  # type: ignore[arg-type]
        except ValueError:
            pass
        else:
            raise AssertionError(f"Очікувався ValueError для {bad_pairs!r}")


if __name__ == "__main__":
    _run_tests()
    print("усі тести пройдено")

    for size in (10, 1000, 100_000):
        test_str = ("AAABCCDDDD" * (size // 10 + 1))[:size]
        _, steps = rle_encode_counted(test_str)
        print(f"size={size}: steps={steps}")
