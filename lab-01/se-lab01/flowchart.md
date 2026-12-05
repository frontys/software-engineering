# Блок-схема (ISO 5807, Mermaid)

```mermaid
flowchart TD
    S([Початок rle_encode]) --> IN[/Вхід: text/]
    IN --> C1{isinstance text, str ?}
    C1 -- Ні --> ERR([Викинути TypeError])
    C1 -- Так --> C2{text == "" ?}
    C2 -- Так --> RET0[/Вивести: []/]
    RET0 --> E([Кінець])
    C2 -- Ні --> INIT[result = [], current_char = text[0], count = 1]
    INIT --> LOOP{Є наступний символ ch у text[1:] ?}
    LOOP -- Ні --> FLUSH[Додати пару current_char, count до result]
    FLUSH --> RET[/Вивести: result/]
    RET --> E
    LOOP -- Так --> C3{ch == current_char ?}
    C3 -- Так --> INC[count = count + 1]
    INC --> LOOP
    C3 -- Ні --> ADD[Додати пару current_char, count; current_char = ch; count = 1]
    ADD --> LOOP
```

| Ромб | Умова в коді (рядок `algo.py`) |
|---|---|
| `isinstance text, str ?` | `if not isinstance(text, str):` (рядок 17) |
| `text == "" ?` | `if text == "":` (рядок 19) |
| `Є наступний символ ch у text[1:] ?` | `for ch in text[1:]:` (рядок 26) |
| `ch == current_char ?` | `if ch == current_char:` (рядок 27) |
