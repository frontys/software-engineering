# Контракт алгоритму

| Поле | Значення |
|---|---|
| Назва й сигнатура функції | `rle_encode(text: str) -> list[tuple[str, int]]` (та обернена `rle_decode(pairs: list[tuple[str, int]]) -> str`) |
| Джерело правила | Golomb S. W. *Run-length encodings*. IEEE Transactions on Information Theory, 1966 (`https://doi.org/10.1109/TIT.1966.1053907`) |
| Вхід і типи | `text: str` (рядок довільної довжини, зокрема порожній `""`); для `rle_decode` — `pairs: list[tuple[str, int]]` |
| Вихід і тип | `list[tuple[str, int]]` — список пар `(символ, довжина серії)`; для `rle_decode` — `str` |
| Передумови | `isinstance(text, str)`; для `rle_decode`: `isinstance(pairs, list)`, кожен елемент — кортеж `(ch, count)` довжини 2, де `isinstance(ch, str)` з `len(ch) == 1`, а `count` — ціле число (`int`, не `bool`) `>= 1` |
| Постумови | Кожна пара має `len(ch) == 1` і `count >= 1`; сусідні пари мають різні символи (`res[i][0] != res[i+1][0]`); сума всіх `count` дорівнює `len(text)`; `rle_decode(rle_encode(text)) == text`; для `""` повертається `[]` |
| Поведінка для недопустимого входу | Для `rle_encode`: якщо `text` не `str` (наприклад `None`, `int`, `list`, `bytes`), викидається `TypeError` з поясненням. Для `rle_decode`: якщо `pairs` не `list` — `TypeError`; якщо елемент некоректний (`count < 1`, `len(ch) != 1`, `bool` замість `int`) — `ValueError` |
| Приклад з картки варіанта | `rle_encode("AAABCCDDDD") == [('A', 3), ('B', 1), ('C', 2), ('D', 4)]` |
