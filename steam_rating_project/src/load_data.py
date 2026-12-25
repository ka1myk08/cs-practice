import csv
from pathlib import Path


def load_games(path=None):
    """Загружает игры из CSV и возвращает список словарей."""
    if path is None:
        path = Path(__file__).resolve().parents[1] / "data" / "source.csv"
    else:
        path = Path(path)

    games = []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {
            "name", "release_date", "genres",
            "positive_ratings", "negative_ratings", "price"
        }
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError("В CSV отсутствуют столбцы: " + ", ".join(sorted(missing)))

        for row in reader:
            try:
                positive = int(float(row["positive_ratings"] or 0))
                negative = int(float(row["negative_ratings"] or 0))
                price = float(row["price"] or 0)
            except (TypeError, ValueError):
                continue

            date_text = (row["release_date"] or "").strip()
            year = None
            if len(date_text) >= 4 and date_text[:4].isdigit():
                year = int(date_text[:4])

            genres = [g.strip() for g in (row["genres"] or "").split(";") if g.strip()]
            total = positive + negative
            rating = positive / total * 100 if total else None

            games.append({
                "name": (row["name"] or "").strip(),
                "release_date": date_text,
                "year": year,
                "genres": genres,
                "positive_ratings": positive,
                "negative_ratings": negative,
                "total_reviews": total,
                "rating": rating,
                "price": price,
            })

    return games
