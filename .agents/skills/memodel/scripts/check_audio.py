"""Compare the ordered encoded audio packets of two media files."""
import argparse
import json
import os
from pathlib import Path
import subprocess


def hashes(path):
    probe = os.environ.get("FFPROBE", "ffprobe")
    env = os.environ.copy()
    if env.get("FFPROBE_LIB_DIR"):
        env["DYLD_LIBRARY_PATH"] = env["FFPROBE_LIB_DIR"]
    result = subprocess.run(
        [probe, "-v", "error", "-select_streams", "a:0", "-show_packets",
         "-show_data_hash", "sha256", "-show_entries", "packet=data_hash",
         "-of", "json", str(path.resolve())],
        env=env, check=True, stdout=subprocess.PIPE, text=True,
    )
    values = [p.get("data_hash", "") for p in json.loads(result.stdout).get("packets", [])]
    if not values or not all(v.startswith("SHA256:") and len(v) == 71 for v in values):
        raise ValueError(f"{path} — нет звука или контрольных сумм SHA-256")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("final", type=Path)
    args = parser.parse_args()
    try:
        original, final = hashes(args.source), hashes(args.final)
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        parser.exit(2, f"{err}\n")
    if original != final:
        parser.exit(1, f"{args.final} — звук отличается, пакетов {len(original)} и {len(final)}\n")
    print(f"{args.final} — совпали все {len(final)} аудиопакетов")


if __name__ == "__main__":
    main()
