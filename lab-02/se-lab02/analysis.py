"""Лабораторна 2. Аналіз репозиторію. Варіант 15: junit-team/junit-framework."""
import math
import os
import re
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# ---- параметри (змінюються на захисті) ----
PERIODS = [2015, 2019, 2023, 2027]   # межі періодів для категорій
TRUCK_THRESHOLDS = [0.3, 0.5, 0.7]
BIG_COMMIT = 1000                     # змінених рядків
EXCLUDE_BOTS = True
SEED = 2026

os.makedirs("charts", exist_ok=True)

commits = pd.read_csv("commits.csv", parse_dates=["date"])
tags = pd.read_csv("tags.csv", parse_dates=["date"])
ownership = pd.read_csv("ownership.csv")
evidence = pd.read_csv("evidence.csv")

# R1. Продукт і якість: які сліди інженерного процесу знайдено в evidence.csv?
print("=== R1. СЛІДИ ПРОЦЕСУ (evidence.csv) ===")
print(evidence.to_string(index=False))

# R2. Релізи: скільки тегів відповідає SemVer 2.0.0, які переходи та паузи між релізами?
print("\n=== R2. РЕЛІЗИ Й SEMVER ===")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)
tags = tags.sort_values("date").reset_index(drop=True)
strict_semver = tags["tag"].apply(lambda t: bool(SEMVER_RE.match(str(t))))
stripped_semver = tags["tag"].apply(
    lambda t: bool(SEMVER_RE.match(re.sub(r"^[rv]", "", str(t))))
)
print(f"Всього тегів: {len(tags)}")
print(f"Строгий SemVer 2.0.0 (без префікса): {strict_semver.sum()} ({strict_semver.mean()*100:.1f}%)")
print(f"SemVer після зняття префікса r/v: {stripped_semver.sum()} ({stripped_semver.mean()*100:.1f}%)")
print(f"Приклади тегів: перші 5 = {tags['tag'].head(5).tolist()}, останні 5 = {tags['tag'].tail(5).tolist()}")

# Мажорні / мінорні / патч-переходи для стабільних релізів X.Y.Z
stable_re = re.compile(r"^[rv]?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
stable_versions = []
for t in tags["tag"]:
    m = stable_re.match(str(t))
    if m:
        stable_versions.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))

major_tr = minor_tr = patch_tr = 0
for (ma1, mi1, pa1), (ma2, mi2, pa2) in zip(stable_versions, stable_versions[1:]):
    if ma2 > ma1:
        major_tr += 1
    elif mi2 > mi1:
        minor_tr += 1
    elif pa2 > pa1:
        patch_tr += 1
print(f"Стабільних релізів X.Y.Z: {len(stable_versions)}; переходи: major={major_tr}, minor={minor_tr}, patch={patch_tr}")

gaps = tags["date"].diff().dt.days.dropna()
max_gap_idx = gaps.idxmax()
print(f"Паузи між тегами (дні): медіана={gaps.median():.1f}, макс={gaps.max():.0f} (між {tags.loc[max_gap_idx-1, 'tag']} та {tags.loc[max_gap_idx, 'tag']})")

# R3. Еволюція: як змінювався розмір за релізами і темп комітів за роками?
print("\n=== R3. ЕВОЛЮЦІЯ (ЗАКОНИ ЛЕМАНА) ===")
print(f"Перший тег: {tags.iloc[0]['tag']} ({tags.iloc[0]['date'].date()}): files={tags.iloc[0]['files']}, code_files={tags.iloc[0]['code_files']}")
print(f"Останній тег: {tags.iloc[-1]['tag']} ({tags.iloc[-1]['date'].date()}): files={tags.iloc[-1]['files']}, code_files={tags.iloc[-1]['code_files']}")

commits["year"] = commits["date"].dt.year
all_by_year = commits.groupby("year").size()
human_commits = commits[commits["bot"] == 0] if EXCLUDE_BOTS else commits
human_by_year = human_commits.groupby("year").size()
bot_by_year = commits[commits["bot"] == 1].groupby("year").size().reindex(all_by_year.index, fill_value=0)
print(f"Діапазон дат комітів: {commits['date'].min().date()} — {commits['date'].max().date()}")
print(f"Усього комітів: {len(commits)}, з них ботів: {commits['bot'].sum()}, людей: {(commits['bot']==0).sum()}")
print("Коміти людей за роками:")
print(human_by_year.to_string())

# R4. Люди: наскільки зосереджено внесок, який фактор автобуса для трьох порогів?
print("\n=== R4. ЛЮДИ ТА ФАКТОР АВТОБУСА ===")
work_commits = human_commits.copy()
author_counts = work_commits["author"].value_counts()
total_work = len(work_commits)
top3_share = author_counts.head(3).sum() / total_work * 100
cum_share = author_counts.cumsum() / total_work
print(f"Унікальних авторів (у вибірці EXCLUDE_BOTS={EXCLUDE_BOTS}): {len(author_counts)}")
print(f"Частка топ-3 авторів у комітах: {top3_share:.1f}%")
for thr in TRUCK_THRESHOLDS:
    bf = int((cum_share >= thr).idxmax() is not None and (cum_share.values < thr).sum() + 1)
    print(f"Фактор автобуса (поріг {int(thr*100)}% комітів): {bf} автор(ів)")

# Перевірка через володіння файлами (ownership.csv)
owner_file_counts = ownership["owner"].value_counts()
owner_cum = owner_file_counts.cumsum() / len(ownership)
bf_files_50 = int((owner_cum.values < 0.5).sum() + 1)
print(f"Володіння файлами (ownership.csv, {len(ownership)} файлів): 50% файлів контролюють {bf_files_50} автор(ів)")

# R5. Процес і зміни: яка частка злиттів, великих комітів та категорії за періодами?
print("\n=== R5. ПРОЦЕС І КАТЕГОРІЇ ЗМІН ===")
merge_total = commits["merge"].mean() * 100
merge_by_year = commits.groupby("year")["merge"].mean() * 100
print(f"Загальна частка merge-комітів: {merge_total:.2f}%")

commits["changed_lines"] = commits["insertions"] + commits["deletions"]
big_share = (commits["changed_lines"] >= BIG_COMMIT).mean() * 100
print(f"Частка великих комітів (>= {BIG_COMMIT} рядків): {big_share:.2f}%")

non_merge = work_commits[work_commits["merge"] == 0].copy()
labels = [f"{PERIODS[i]}-{PERIODS[i+1]-1}" for i in range(len(PERIODS) - 1)]
non_merge["period"] = pd.cut(non_merge["year"], bins=[p - 0.5 for p in PERIODS], labels=labels)
cat_period = pd.crosstab(non_merge["period"], non_merge["category"], normalize="index") * 100
print("Категорії не-merge комітів за періодами (%):")
print(cat_period.round(1).to_string())

# Додаткові перевірки кодом (Частина А: альтернативні пояснення)
print("\n=== ПЕРЕВІРКИ З ЧАСТИНИ А ===")
# Перевірка 1: Чи пояснюється низький % строгого SemVer лише префіксом 'r' чи також milestone/RC?
non_strict_tags = tags[~strict_semver]["tag"].astype(str)
has_r_prefix = non_strict_tags.str.startswith("r").sum()
has_pre_release = tags["tag"].astype(str).str.contains(r"-(M|RC|alpha|beta)", regex=True).sum()
print(f"Перевірка 1 (SemVer): з {len(non_strict_tags)} нестрогих тегів {has_r_prefix} мають префікс 'r'; pre-release (M/RC) тегів усього: {has_pre_release}")

# Перевірка 2: Наскільки боти (Dependabot/Renovate/etc.) впливають на статистику за роками?
print("Перевірка 2 (боти по роках):", bot_by_year[bot_by_year > 0].to_dict())

# Перевірка 3: Зростання чи стабілізація кодових файлів після 2020 року (реліз JUnit 5.7+)
post2020 = tags[tags["date"].dt.year >= 2020]
print(f"Перевірка 3 (зростання після 2020): code_files з {post2020.iloc[0]['code_files']} ({post2020.iloc[0]['tag']}) до {post2020.iloc[-1]['code_files']} ({post2020.iloc[-1]['tag']})")

# Побудова 4 графіків
plt.figure(figsize=(9, 4.5))
plt.plot(tags["date"], tags["files"], label="Усі файли", linewidth=1.8)
plt.plot(tags["date"], tags["code_files"], label="Файли коду", linewidth=1.8)
plt.title("R3: Розмір дерева junit-framework за релізами")
plt.xlabel("Дата релізу")
plt.ylabel("Кількість файлів")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("charts/01_release_size.png", dpi=150)
plt.close()

plt.figure(figsize=(9, 4.5))
years = all_by_year.index
plt.bar(years - 0.18, human_by_year.reindex(years, fill_value=0), width=0.36, label="Люди")
plt.bar(years + 0.18, bot_by_year.reindex(years, fill_value=0), width=0.36, label="Боти")
plt.title("R3: Кількість комітів junit-framework за роками")
plt.xlabel("Рік")
plt.ylabel("Кількість комітів")
plt.xticks(years, rotation=45)
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("charts/02_commits_per_year.png", dpi=150)
plt.close()

plt.figure(figsize=(9, 4.5))
plt.plot(merge_by_year.index, merge_by_year.values, marker="o", linewidth=1.8)
plt.title("R5: Частка merge-комітів за роками (%)")
plt.xlabel("Рік")
plt.ylabel("Частка merge (%)")
plt.xticks(merge_by_year.index, rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("charts/03_merge_share_per_year.png", dpi=150)
plt.close()

ax = cat_period.plot(kind="bar", stacked=True, figsize=(9, 5))
ax.set_title("R5: Категорії змін за періодами (%)")
ax.set_xlabel("Період")
ax.set_ylabel("Частка (%)")
ax.legend(title="Категорія", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/04_categories_by_period.png", dpi=150)
plt.close()

# Вибірка для sample30.md: 30 комітів без злиттів
print("\n=== SAMPLE 30 (SEED=2026) ===")
sample = commits[commits["merge"] == 0].sample(30, random_state=SEED)
for i, row in enumerate(sample.itertuples(), 1):
    subj = subprocess.check_output(
        ["git", "-C", "repo", "log", "-1", "--format=%s", row.hash],
        text=True, encoding="utf-8", errors="replace"
    ).strip()
    print(f"{i:2d} | {row.hash} | {row.date.strftime('%Y-%m-%d')} | {row.category} | {subj}")
