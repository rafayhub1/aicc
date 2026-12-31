"""Run from the repo to refresh the Flutter handbook fallback without cloud access."""
from pathlib import Path
import json
from app.handbook import QUESTION_ALIASES, load_entries
from app.rag import PUNJABI


def snapshot():
    return [
        {**{k: e[k] for k in ("id","q","uq","rq","answer","ua","ra","place_id")},
         "aliases": QUESTION_ALIASES.get(e["id"], {}),
         "pa": list(PUNJABI.get(e["id"],()))}
        for e in load_entries()
    ]


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "aicc/assets/handbook/rules.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(snapshot(), ensure_ascii=False, indent=2)+"\n", encoding="utf-8",newline="\n")
