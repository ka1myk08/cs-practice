import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def main():
    corpus_path = BASE_DIR / "corpus.json"
    index_path = BASE_DIR / "index.json"
    records = json.loads(corpus_path.read_text(encoding="utf-8"))

    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")
    model = os.getenv("EMBEDDING_MODEL")
    if not all([api_key, base_url, model]):
        raise SystemExit("Не заполнены LLM_API_KEY, LLM_BASE_URL или EMBEDDING_MODEL в файле .env")

    client = OpenAI(api_key=api_key, base_url=base_url)
    prefix = os.getenv("DOCUMENT_PREFIX", "")
    batch_size = int(os.getenv("EMBEDDING_BATCH_SIZE", "32"))

    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]
        inputs = [prefix + item["text"] for item in batch]
        response = client.embeddings.create(model=model, input=inputs)
        for item in response.data:
            batch[item.index]["embedding"] = item.embedding
        print(f"Обработано фрагментов: {min(start + batch_size, len(records))}/{len(records)}")

    dimensions = {len(item["embedding"]) for item in records}
    if len(dimensions) != 1:
        raise ValueError(f"У векторов разная размерность: {dimensions}")
    index_path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    print(f"Готово: {len(records)} фрагментов; размерность вектора: {next(iter(dimensions))}")
    print(f"Индекс сохранён: {index_path}")


if __name__ == "__main__":
    main()
