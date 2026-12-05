# Лабораторна робота №2. Аналіз програмної системи як інженерного продукту

- **Дисципліна:** Основи програмної інженерії
- **Студент:** Тур Павло Максимович, група ПЗ-26-1д
- **Варіант:** 15 — `junit-team/junit-framework` (`https://github.com/junit-team/junit-framework`)

## Склад папки
- `analysis.py` — скрипт аналізу R1–R5 та генерації 4 графіків (`charts/*.png`)
- `repo_metrics.py` — скрипт збору метрик (оригінал із шаблону)
- `commits.csv`, `tags.csv`, `ownership.csv`, `evidence.csv` — зібрані метрики без ручних правок
- `passport.md` — паспорт продукту (12 полів + обмеження)
- `sample30.md` — ручна перевірка 30 не-merge комітів (`SEED = 2026`)
- `draft.md`, `prompts.md`, `review.md`, `declaration.md` — журнал до/після ШІ та декларація RAID-G
- `charts/` — 4 підписані графіки (`01_release_size.png` .. `04_categories_by_period.png`)

## Запуск
```bash
python analysis.py
```
*(Локальна папка `repo/` не комітиться на GitHub — додайте `repo/` у `.gitignore`.)*
