from pathlib import Path
import csv
import sys
import numpy as np
import matplotlib.pyplot as plt

from load_data import load_games


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CHARTS = ROOT / "charts"
MIN_REVIEWS = 100


def mean(values):
    return sum(values) / len(values) if values else 0


def count_by_genre(games):
    """Считает число игр, средний рейтинг и отзывы по каждому жанру."""
    grouped = {}
    for game in games:
        if game["rating"] is None:
            continue
        for genre in game["genres"]:
            grouped.setdefault(genre, []).append(game)
    result = {}
    for genre, items in grouped.items():
        result[genre] = {
            "games": len(items),
            "rating": mean([g["rating"] for g in items]),
            "reviews": sum(g["total_reviews"] for g in items),
        }
    return result


def average_by_year(games):
    grouped = {}
    for game in games:
        if game["year"] is not None and game["rating"] is not None:
            grouped.setdefault(game["year"], []).append(game["rating"])
    return {year: mean(values) for year, values in sorted(grouped.items())}


def compare_genres(games, first="Action", second="Indie"):
    result = {}
    for genre in (first, second):
        ratings = [
            game["rating"] for game in games
            if genre in game["genres"]
            and game["rating"] is not None
            and game["total_reviews"] >= MIN_REVIEWS
        ]
        result[genre] = {"count": len(ratings), "mean_rating": mean(ratings)}
    return result


def save_datalens_csv(games, path):
    """Создаёт плоский CSV: одна строка на игру и один основной жанр."""
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        fields = [
            "name", "genre", "release_date", "year", "positive_ratings",
            "negative_ratings", "total_reviews", "rating_percent", "price"
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for game in games:
            if game["rating"] is None:
                continue
            writer.writerow({
                "name": game["name"],
                "genre": game["genres"][0] if game["genres"] else "Unknown",
                "release_date": game["release_date"],
                "year": game["year"] if game["year"] is not None else "",
                "positive_ratings": game["positive_ratings"],
                "negative_ratings": game["negative_ratings"],
                "total_reviews": game["total_reviews"],
                "rating_percent": round(game["rating"], 2),
                "price": game["price"],
            })


def make_charts(games):
    CHARTS.mkdir(exist_ok=True)
    yearly = average_by_year(games)
    if yearly:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(list(yearly.keys()), list(yearly.values()), marker="o")
        ax.set_title("Средний пользовательский рейтинг по годам выхода")
        ax.set_xlabel("Год выхода")
        ax.set_ylabel("Положительные отзывы, %")
        ax.grid(True, alpha=0.3)
        fig.savefig(CHARTS / "by_year.png", dpi=160, bbox_inches="tight")
        plt.close(fig)

    genre_data = count_by_genre(games)
    popular = sorted(
        [(g, d["rating"]) for g, d in genre_data.items() if d["games"] >= 10],
        key=lambda item: item[1], reverse=True
    )[:15]
    if popular:
        labels = [x[0] for x in popular]
        values = [x[1] for x in popular]
        fig, ax = plt.subplots(figsize=(11, 6))
        ax.bar(labels, values)
        ax.set_title("Средний рейтинг по жанрам (не менее 10 игр)")
        ax.set_xlabel("Жанр")
        ax.set_ylabel("Положительные отзывы, %")
        ax.set_ylim(0, 100)
        ax.tick_params(axis="x", rotation=45)
        fig.savefig(CHARTS / "by_genre.png", dpi=160, bbox_inches="tight")
        plt.close(fig)

    ratings = [g["rating"] for g in games if g["rating"] is not None]
    if ratings:
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.hist(ratings, bins=20, edgecolor="black")
        ax.set_title("Распределение пользовательских рейтингов игр")
        ax.set_xlabel("Положительные отзывы, %")
        ax.set_ylabel("Количество игр")
        fig.savefig(CHARTS / "rating_distribution.png", dpi=160, bbox_inches="tight")
        plt.close(fig)

    scatter_games = [
        g for g in games
        if g["rating"] is not None and g["price"] >= 0 and g["total_reviews"] > 0
    ]
    if scatter_games:
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.scatter(
            [g["price"] for g in scatter_games],
            [g["rating"] for g in scatter_games],
            alpha=0.35
        )
        ax.set_title("Связь цены игры и доли положительных отзывов")
        ax.set_xlabel("Цена (GBP, по исходному набору)")
        ax.set_ylabel("Положительные отзывы, %")
        fig.savefig(CHARTS / "price_vs_rating.png", dpi=160, bbox_inches="tight")
        plt.close(fig)


def write_answers(games):
    valid = [g for g in games if g["rating"] is not None]
    genre_data = count_by_genre(games)
    eligible = {k: v for k, v in genre_data.items() if v["games"] >= 10}
    best_genre = max(eligible, key=lambda k: eligible[k]["rating"]) if eligible else "Недостаточно данных"
    yearly = average_by_year(games)
    comparison = compare_genres(games, "Action", "Indie")

    lines = [
        f"Строк с играми прочитано: {len(games)}",
        f"Игр с рассчитанным рейтингом: {len(valid)}",
        f"Средний рейтинг всех игр: {mean([g['rating'] for g in valid]):.2f}%",
        f"Жанр с самым высоким средним рейтингом (минимум 10 игр): {best_genre}",
    ]
    if best_genre != "Недостаточно данных":
        lines.append(f"Средний рейтинг жанра {best_genre}: {eligible[best_genre]['rating']:.2f}%")
    if yearly:
        best_year = max(yearly, key=yearly.get)
        lines.append(f"Год с самым высоким средним рейтингом: {best_year} ({yearly[best_year]:.2f}%)")
        lines.append("Рейтинг по годам:")
        for year, value in yearly.items():
            lines.append(f"  {year}: {value:.2f}%")
    for genre, info in comparison.items():
        lines.append(
            f"Сравнение {genre} (игр с >= {MIN_REVIEWS} отзывами): "
            f"{info['count']} игр, средний рейтинг {info['mean_rating']:.2f}%"
        )
    avg_reviews = mean([g["total_reviews"] for g in valid])
    lines.append(f"Среднее количество отзывов на игру: {avg_reviews:.2f}")

    values = np.array([g["positive_ratings"] for g in games], dtype=float)
    lines.append("")
    lines.append("NUMPY")
    lines.append(f"Форма массива положительных отзывов: {values.shape}")
    lines.append(f"Среднее положительных отзывов: {values.mean():.2f}")
    lines.append(f"Максимум положительных отзывов: {values.max():.2f}")
    lines.append(f"Количество значений выше среднего: {len(values[values > values.mean()])}")

    table = np.array(
        [[g["positive_ratings"], g["negative_ratings"]] for g in games],
        dtype=float
    )
    lines.append(f"Форма таблицы [positive, negative]: {table.shape}")
    lines.append(f"Первые три строки и два столбца: {table[:3, :2].tolist()}")

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "answers.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main():
    try:
        games = load_games()
    except FileNotFoundError:
        print("Не найден файл data/source.csv. Скачайте steam.csv и сохраните его как data/source.csv.")
        sys.exit(1)
    if not games:
        print("В CSV не найдено корректных строк.")
        sys.exit(1)

    write_answers(games)
    save_datalens_csv(games, RESULTS / "datalens_games.csv")
    make_charts(games)
    print("\nГотово: results/answers.txt, results/datalens_games.csv и графики в charts/.")


if __name__ == "__main__":
    main()
