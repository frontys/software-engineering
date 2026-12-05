# Діаграма Ганта

```mermaid
gantt
    title Каталог дипломних робіт (очікувано 38 роб. дн., дедлайн 50 роб. дн.)
    dateFormat YYYY-MM-DD
    excludes weekends

    section 1. Аналіз і дизайн
    1.1 Вимоги, БД та UI (Dev1)              :crit, p11, 2026-09-07, 4d
    1.2 Середовище та CI (Dev2)              :crit, p12, after p11, 3d

    section 2. Подання анотації
    2.1 Форма подання й валідація (Dev1)     :crit, p21, after p12, 5d
    2.2 Оцифрування архіву 10 р. (Dev2)      :p22, after p11, 10d

    section 3. Пошук
    3.1 Індексація та пошук (Dev2)           :crit, p31, after p21, 6d
    3.2 Інтерфейс видачі (Dev2)              :crit, p32, after p31, 5d

    section 4. Модерація
    4.1 Черга модерації й статуси (Dev1)     :p41, after p21, 6d
    4.2 Ролі та сповіщення (Dev2)            :p42, after p41, 3d

    section 5. Статистика тем
    5.1 Агрегація тем (Dev1)                 :p51, after p22, 4d
    5.2 Дашборд та експорт (Dev1)            :p52, after p51, 4d

    section 6. Якість і запуск
    6.1 Автотести (QA)                       :crit, p61, after p32, 6d
    6.2 Навантаження й багфікс (QA+Dev)      :crit, p62, after p61, 4d
    6.3 Реліз та приймання (PM)              :crit, p63, after p62, 3d
```
