"""Compare a preselected cohort of similarly aged Reels, without network access."""
import argparse
import json
import math
from pathlib import Path
from statistics import median


def number(row, field):
    value = row.get(field)
    if value is None or value == "":
        return None
    n = float(value)
    if not math.isfinite(n) or n < 0:
        raise ValueError(f"Недопустимое значение {field}")
    return n


def ratio(a, b, scale):
    return scale * a / b if a is not None and b else None


def metrics(row, skip_percent=False):
    reach = number(row, "media_reach")
    seconds = ratio(number(row, "media_reel_avg_watch_time"), 1000, 1)
    skip = number(row, "media_reel_skip_rate")
    if skip is not None:
        skip *= 1 if skip_percent else 100
        if skip > 100:
            raise ValueError("Проверь единицы пропусков и --skip-percent")
    return dict(views=number(row, "media_views"), reach=reach, skip_pct=skip,
                watch_s=seconds, watch_pct=ratio(seconds, number(row, "duration_s"), 100),
                shares_per_1000=ratio(number(row, "media_shares"), reach, 1000),
                saves_per_1000=ratio(number(row, "media_saved"), reach, 1000),
                follows_per_1000=ratio(number(row, "media_follows"), reach, 1000))


def compare(rows, skip_percent=False):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Нет группы для сравнения")
    seen = set()
    cohort = {}
    eligible = set()
    for row in rows:
        link = (row.get("media_permalink") or "").split("?")[0].rstrip("/")
        mid = str(row.get("media_id") or "")
        keys = {k for k in (mid, link.split("/")[-1]) if k}
        if not keys or seen.intersection(keys):
            raise ValueError("Нужны уникальные публикации с ID или ссылкой")
        seen.update(keys)
        cohort[link or mid] = metrics(row, skip_percent)
        if row.get("format_kind") == "girl_episode" and row.get("project_caption") is True:
            eligible.add(link or mid)
    result = {}
    for key, values in cohort.items():
        skip = values["skip_pct"]
        recommend = key in eligible and (None if skip is None else skip > 50)
        result[key] = {"recommend_rework_and_unpublish": recommend}
        for name, value in values.items():
            peers = [r[name] for other, r in cohort.items()
                     if other != key and r[name] is not None]
            result[key][name] = dict(value=value, n=len(peers),
                                     median=median(peers) if peers else None)
        result[key]["views_multiple"] = ratio(values["views"], result[key]["views"]["median"], 1)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--skip-percent", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"))
        rows = data.get("data") if isinstance(data, dict) else data
        print(json.dumps(compare(rows, args.skip_percent), indent=2))
    except (OSError, ValueError, TypeError, AttributeError) as error:
        parser.error(str(error))
