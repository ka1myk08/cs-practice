# Как собрать дашборд в Yandex DataLens

1. Сначала запустите `python src/analysis.py`.
2. В DataLens создайте подключение к файлу и загрузите `results/datalens_games.csv`.
3. Создайте датасет на основе загруженного файла.
4. Проверьте типы полей: `year`, `positive_ratings`, `negative_ratings`, `total_reviews`, `rating_percent`, `price` должны быть числовыми; `genre`, `name`, `release_date` — строковыми/датой.
5. Создайте чарты:
   - **Средний рейтинг по жанрам**: столбчатая диаграмма; X = `genre`, Y = AVG(`rating_percent`); фильтр/ограничение по числу игр при необходимости.
   - **Средний рейтинг по годам**: линейная диаграмма; X = `year`, Y = AVG(`rating_percent`).
   - **Распределение рейтингов**: гистограмма по `rating_percent`.
   - **Цена и рейтинг**: точечная диаграмма; X = `price`, Y = `rating_percent`.
   - **Таблица игр**: `name`, `genre`, `year`, `rating_percent`, `total_reviews`, `price`.
6. Добавьте фильтры по `genre` и `year`.
7. Добавьте KPI: количество игр (COUNT), средний рейтинг (AVG rating_percent), среднее число отзывов (AVG total_reviews).
8. Разместите чарты на одном дашборде, добавьте заголовок «Рейтинги игр в Steam».
9. Сохраните скриншот дашборда в `dashboard/dashboard.png`, а опубликованную ссылку — в `dashboard/LINK.txt`.

Важно: `genre` в подготовленном CSV — первый жанр из исходного списка. Это сделано, чтобы получить одну строку на игру для удобной загрузки в DataLens. В Python-анализе учитываются все жанры игры.
