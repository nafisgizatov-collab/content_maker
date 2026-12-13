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
            "Наблюдения перфекциониста анимации", "Критик-перфекционист анимации", "Итог"]
    fields = []
    for line in block.splitlines():
        key, sep, value = line.partition(" — ")
        if key.removeprefix("- ") in keys and sep:
            fields.append((key.removeprefix("- "), value.strip()))
    if [k for k, _ in fields] != keys:
        raise ValueError("Незавершённый раунд или нарушен порядок полей")
    digest, empathy, first, logic, second, animation, third, result = [v for _, v in fields]
    if digest != expected:
        raise ValueError("Изменился комплект выпуска")
    for notes in (empathy, logic, animation):
        if not re.search(r"\b\d+:[0-5]\d\b", notes):
            raise ValueError("Нужны наблюдения всех трёх критиков с таймкодами")
    if first != "Можно выкладывать" or second != first or third != first or result != "Принято":
        raise ValueError("Нет трёх положительных решений и итога «Принято»")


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
