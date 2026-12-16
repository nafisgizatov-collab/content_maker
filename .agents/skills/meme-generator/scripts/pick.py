"""Read the Markdown catalogue. No network, writes or external dependencies."""
import argparse
import random
import re
from pathlib import Path

SHELVES = dict(R="refs", A="adult", F="food", W="work", M="money", D="friends")
ACTORS = ["Скептик", "Душа вечеринки", "Сплетница", "Невозмутимый", "Советчик",
          "Паникёр", "Девушка", "Парень", "Батя", "Пёс"]
BASE = Path(__file__).resolve().parents[1] / "references"


def catalogue():
    cards = {}
    seen = set()
    for prefix, name in SHELVES.items():
        path = BASE / (name + ".md")
        lines = [s for s in path.read_text(encoding="utf-8").splitlines() if s.startswith("|")]
        if len(lines) < 3:
            raise ValueError(f"{path}: нет карточек")
        for line in lines[2:]:
            row = [s.strip() for s in line.strip("|").split("|")]
            if len(row) != 7 or not all(row) or not re.fullmatch(prefix + r"\d{2,}", row[0]):
                raise ValueError(f"{path}: {line}")
            code, actor, title, caption, start, end, loop = row
            if actor not in {f"{i:02}" for i in range(1, len(ACTORS)+1)}:
                raise ValueError(f"{code}: неизвестный герой")
            if code in cards or caption.casefold() in seen or end.casefold() in seen:
                raise ValueError(f"{code}: повтор")
            seen.update((caption.casefold(), end.casefold()))
            cards[code] = row
    return cards


def main():
    parser = argparse.ArgumentParser(description="Сценарии для TikTok @appleuser22366980")
    parser.add_argument("--topic", choices=SHELVES.values())
    parser.add_argument("--id", type=str.upper)
    parser.add_argument("--actor", choices=[f"{i:02}" for i in range(1, len(ACTORS)+1)])
    parser.add_argument("--contains", default="")
    parser.add_argument("--exclude", nargs="*", default=[], type=str.upper)
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cards = catalogue()
    if args.check:
        print("Всего", len(cards), {n: sum(k.startswith(p) for k in cards) for p, n in SHELVES.items()})
        return
    if args.count < 1:
        parser.error("Нужно положительное число карточек")
    pool = []
    for code, row in cards.items():
        if code in args.exclude or (args.id and code != args.id):
            continue
        if args.topic and SHELVES[code[0]] != args.topic:
            continue
        if not (args.id or args.topic) and code.startswith("R"):
            continue
        if args.actor and args.actor != row[1]:
            continue
        if args.contains and not re.search(r"(?<!\w)" + re.escape(args.contains) + r"(?!\w)",
                                           " ".join(row[2:]), re.IGNORECASE):
            continue
        pool.append(row)
    if not pool:
        parser.error("Нет подходящей карточки. Проверь код и фильтры.")
    if len(pool) < args.count:
        print(f"Доступно {len(pool)} из {args.count} без повторов.")
    for code, actor, title, caption, start, end, loop in random.sample(pool, min(len(pool), args.count)):
        print(f"## {code} · {title} · {actor} {ACTORS[int(actor)-1]}")
        print(f"- С первого кадра — «{caption}»\n- 0–3 с — {start}\n- 3–5 с — {end}\n- Звук и повтор — {loop}\n")


if __name__ == "__main__":
    main()
