import json
from pathlib import Path


def load_highscores(path: Path) -> list[tuple[str, int]]:
    """Return the 10 best scores (name, score) sorted"""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        scores = [(str(s["name"]), int(s["score"])) for s in data]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    scores.sort(key=lambda s: s[1], reverse=True)
    return scores[:10]


def save_highscore(path: Path, name: str, score: int) -> None:
    """Add a score to the file"""
    scores = load_highscores(path)
    scores.append((name, score))
    scores.sort(key=lambda s: s[1], reverse=True)
    data = [{"name": n, "score": s} for n, s in scores[:10]]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    except OSError as e:
        print(f"error saving the highscores: {e}")
