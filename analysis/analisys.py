import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from textwrap import fill
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def func(file):
    results = []
    for column in file.columns[1:]:
        count = np.sum(file[column] == 1)
        percent = count / len(file) * 100
        results.append([column, count, round(percent, 1)])
    result = pd.DataFrame(
        results,
        columns=["Функция", "Количество", "Процент"]
    )
    return result.sort_values("Процент", ascending=False)


competitor_data = pd.read_csv(
    os.path.join(BASE_DIR, "competitor_data.csv")
)
survey_data = pd.read_csv(
    os.path.join(BASE_DIR, "survey_data.csv")
)

competitors = func(competitor_data)
survey = func(survey_data)

print("Анализ конкурентов:\n", competitors.to_string(index=False))
print("\nАнализ опроса:\n", survey.to_string(index=False))

# 1. Столбчатый график: распространённость функций у конкурентов
plt.figure(figsize=(11, 5.5))
plt.barh(competitors["Функция"], competitors["Процент"], color="#3978B9", height=0.6)

for i, percent in enumerate(competitors["Процент"]):
    plt.text(percent + 1.5, i, f"{percent:g}%", va="center", fontsize=11)

plt.title(f"Наличие функций у конкурентов ({len(competitor_data)} сервисов)",
          fontsize=16, fontweight="bold", pad=16)
plt.xlabel("Доля сервисов, %")
plt.ylabel("Функции приложения")
plt.xlim(0, 110)
plt.xticks(range(0, 101, 10))
plt.gca().invert_yaxis()
plt.gca().set_axisbelow(True)
plt.grid(axis="x", linestyle="--", alpha=0.35)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "competitor.png"), dpi=160)

# 2. Точечный график: популярность функций в моделировании опроса
plt.figure(figsize=(13, 6))
positions = range(len(survey))
plt.scatter(positions, survey["Процент"], color="#168A91", s=100, zorder=3)

for i, percent in enumerate(survey["Процент"]):
    plt.text(i, percent + 3, f"{percent:g}%", ha="center", fontsize=11)

plt.title(f"Популярность функций в моделировании опроса ({len(survey_data)} анкет)",
          fontsize=16, fontweight="bold", pad=16)
plt.xlabel("Функции приложения")
plt.ylabel("Доля положительных ответов, %")
plt.xticks(positions, [fill(name, width=15) for name in survey["Функция"]])
plt.yticks(range(0, 101, 10))
plt.ylim(0, 108)
plt.xlim(-0.6, len(survey) - 0.4)
plt.gca().set_axisbelow(True)
plt.grid(axis="y", linestyle="--", alpha=0.35)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "survey.png"), dpi=160)

# 3. Круговая диаграмма: сколько функций выбрано в каждой анкете
selected = survey_data.iloc[:, 1:].sum(axis=1)
counts = [
    (selected <= 3).sum(),
    selected.between(4, 6).sum(),
    (selected >= 7).sum()
]
labels = ["0–3 функции", "4–6 функций", "7–10 функций"]

plt.figure(figsize=(8, 6))
plt.pie(
    counts,
    labels=[f"{name}\n{count} анкет" for name, count in zip(labels, counts)],
    colors=["#9AAFC5", "#3978B9", "#168A91"],
    autopct="%1.1f%%",
    startangle=90,
    pctdistance=0.7,
    textprops={"fontsize": 11},
    wedgeprops={"edgecolor": "white", "linewidth": 2}
)
plt.title(f"Количество выбранных функций в анкете\nУчебное моделирование: {len(survey_data)} анкет",
          fontsize=15, fontweight="bold", pad=18)
plt.axis("equal")
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "distribution.png"), dpi=160)

plt.show()
