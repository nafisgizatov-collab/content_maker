"""Verify the latest review recorded in the episode card. Never uploads files."""
import argparse
import hashlib
from pathlib import Path
import re
import sys


def fingerprint(files):
    bundle = hashlib.sha256()
    for path in files:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                raise ValueError(f"Пустой файл {path}")
            while chunk:
                digest.update(chunk)
                chunk = stream.read(1024 * 1024)
        bundle.update(digest.digest())
    return bundle.hexdigest()


def check(card, expected):
    rounds = re.split(r"(?m)^### Раунд\b[^\n]*$", card)
    if len(rounds) < 2:
        raise ValueError("Нет раунда приёмки")
    block = re.split(r"(?m)^#{1,3} ", rounds[-1], maxsplit=1)[0]
    keys = ["Комплект SHA-256", "Наблюдения эмпата", "Критик-эмпат",
            "Наблюдения логика", "Критик-логик",
            "Наблюдения перфекциониста анимации", "Критик-перфекционист анимации",
            "Наблюдения звукорежиссёра", "Video Understanding", "Звукорежиссёр",
            "Наблюдения ответственного за движимые объекты", "Кадров в экспорте",
            "Проверены кадры", "Слои и фазы", "Полутени", "Ответственный за движимые объекты",
            "Наблюдения художника-постановщика", "Безопасные зоны Reels", "Критик-художник-постановщик",
            "Первые три секунды", "Удержание до развязки", "Критик-аналитик", "Итог"]
    fields = []
    for line in block.splitlines():
        key, sep, value = line.partition(" — ")
        if key.removeprefix("- ") in keys and sep:
            fields.append((key.removeprefix("- "), value.strip()))
    if [k for k, _ in fields] != keys:
        raise ValueError("Незавершённый раунд или нарушен порядок полей")
    values = dict(fields)
    digest = values["Комплект SHA-256"]
    if digest != expected:
        raise ValueError("Изменился комплект выпуска")
    for notes in (values[key] for key in keys if key.startswith("Наблюдения ") or key == "Полутени"):
        if not re.search(r"\b\d+:[0-5]\d\b", notes):
            raise ValueError("Нужны наблюдения первых шести ролей с таймкодами")
    for key in ("Первые три секунды", "Удержание до развязки"):
        note = values[key]
        if not note.startswith("Да.") or not re.search(r"[а-яА-ЯёЁa-zA-Z]", note[3:]):
            raise ValueError(f"{key} — требуется положительный ответ с обоснованием")
        times = [int(m) * 60 + int(s) for m, s in re.findall(r"\b(\d+):([0-5]\d)\b", note)]
        if not times or (key == "Первые три секунды" and times[0] > 3):
            raise ValueError(f"{key} — проверь таймкод")
        if key == "Удержание до развязки" and max(times) <= 3:
            raise ValueError("Укажи наблюдение после первых трёх секунд")
    if values["Video Understanding"] != "Проверены видео и звук":
        raise ValueError("Не завершён просмотр Video Understanding со звуком")
    if values["Безопасные зоны Reels"] != "Проверены":
        raise ValueError("Не проверены безопасные зоны Reels")
    if not re.search(r"[а-яА-ЯёЁa-zA-Z]", values["Наблюдения художника-постановщика"]):
        raise ValueError("Опиши постановку кадра")
    count = int(values["Кадров в экспорте"])
    if count < 1 or values["Проверены кадры"] != f"0–{count-1}" or values["Слои и фазы"] != "Проверены":
        raise ValueError("Не подтверждена проверка всех кадров, слоёв и фаз")
    votes = [values[key] for key in keys if key.startswith("Критик-") or key in ("Звукорежиссёр", "Ответственный за движимые объекты")]
    if votes != ["Можно выкладывать"] * 7 or values["Итог"] != "Принято":
        raise ValueError("Нет семи положительных решений и итога «Принято»")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, metavar="FILE")
    parser.add_argument("--card", type=Path)
    args = parser.parse_args()
    if len(args.files) not in (1, 3):
        parser.error("Укажи MP4 либо MP4, обложку и подпись по порядку")
    try:
        digest = fingerprint(args.files)
        if args.card:
            check(args.card.read_text(encoding="utf-8-sig"), digest)
            print("Проверен комплект" if len(args.files) == 3 else "Проверен только ролик")
        print(digest)
    except (OSError, ValueError) as error:
        sys.exit(f"Приёмка не подтверждена. {error}")


if __name__ == "__main__":
    main()
