# Псевдокод

Ключові слова: ПОЧАТОК, КІНЕЦЬ, ЯКЩО … ТО … ІНАКШЕ, ДЛЯ … ВІД … ДО, ПОКИ, ПОВЕРНУТИ.

```text
ПОЧАТОК rle_encode(text)
  ЯКЩО text НЕ Є рядком (str) ТО
    ВИКИНУТИ TypeError("Вхідний аргумент text має бути рядком (str).")
  КІНЕЦЬ ЯКЩО

  ЯКЩО text == "" ТО
    ПОВЕРНУТИ []
  КІНЕЦЬ ЯКЩО

  result <- []
  current_char <- text[0]
  count <- 1

  ДЛЯ i ВІД 1 ДО довжина(text) - 1
    ch <- text[i]
    ЯКЩО ch == current_char ТО
      count <- count + 1
    ІНАКШЕ
      ДОДАТИ (current_char, count) ДО result
      current_char <- ch
      count <- 1
    КІНЕЦЬ ЯКЩО
  КІНЕЦЬ ДЛЯ

  ДОДАТИ (current_char, count) ДО result
  ПОВЕРНУТИ result
КІНЕЦЬ
```

Ранні виходи:
1. Рядок 17–18 `algo.py`: `if not isinstance(text, str): raise TypeError(...)` — відхилення недопустимого типу входу до початку обробки.
2. Рядок 19–20 `algo.py`: `if text == "": return []` — миттєве повернення порожнього списку для порожнього рядка.
