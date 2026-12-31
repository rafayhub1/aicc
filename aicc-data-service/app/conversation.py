"""UniBot's request-scoped dialogue manager. Only canonical FAQ text supplies facts."""
import math
import re
from collections import Counter
from functools import lru_cache

from app.handbook import (
    HANDBOOK_PATH, clarification_text, detect_language, exact_question, load_entries,
    localized_answer, missing_handbook_answer, normalize_question, plan_reply,
)
from app.knowledge import linked_place_ids


def _features(text):
    # Character n-grams survive common spelling variations across all three scripts.
    return Counter(
        word[i:i+3] for token in re.findall(r"\w+", text.casefold())
        if len(token) > 2 for word in [" " + token + " "]
        for i in range(len(word)-2)
    )


def _vector(features, idf):
    weights = {k: v * idf[k] for k, v in features.items() if k in idf}
    norm = math.sqrt(sum(v*v for v in weights.values())) or 1
    return {k: v/norm for k, v in weights.items()}


@lru_cache(maxsize=1)
def _index(stamp):
    samples = [(e["id"], _features(e[field])) for e in load_entries()
               for field in ("q", "uq", "rq") if e.get(field)]
    freq = Counter(k for _, features in samples for k in features)
    idf = {k: 1 + math.log((len(samples)+1)/(n+1)) for k, n in freq.items()}
    return idf, [(key, _vector(features, idf)) for key, features in samples]


def _nearest(message):
    """Nearest-neighbour fallback for misspelled questions. Abstain on ties."""
    idf, examples = _index(HANDBOOK_PATH.stat().st_mtime_ns)
    features = _features(message)
    if len(features) < 8 or len(features.keys() & idf.keys()) < .60 * len(features):
        return None
    v = _vector(features, idf)
    scores = Counter()
    for key, sample in examples:
        scores[key] = max(scores[key], sum(w * v.get(k, 0) for k, w in sample.items()))
    if len(scores) < 2:
        return None
    (best, score), (_, second) = scores.most_common(2)
    return best if score >= .64 and score-second > .13 else None


def _context(history, entries):
    # Resolve only known answers and menu choices. Never copy instructions or
    # arbitrary claims from client-supplied assistant turns.
    for turn in reversed(history[-6:]):
        if turn.get("role") != "assistant":
            continue
        content = turn["content"].strip()
        options = []
        for line in content.splitlines():
            if line.startswith("- "):
                for e in entries:
                    if line[2:] in (e["q"], e["uq"], e["rq"]):
                        options.append(e["id"])
                        break
        if options:
            return None, options
        for e in entries:
            if any(e.get(k) and e[k] in content for k in ("answer", "ua", "ra")):
                return e["id"], []
    return None, []


def respond(message: str, history: list[dict]) -> tuple[str, list[str]]:
    text, places, _ = resolve(message, history)
    return text, places


def resolve(message: str, history: list[dict]) -> tuple[str, list[str], str | None]:
    """Return the actual rule ID alongside the text, including for follow-ups."""
    entries = {e["id"]: e for e in load_entries()}
    prior, choices = _context(history, entries.values())
    q = normalize_question(message)
    language = detect_language(message)

    def answer(key):
        entry = entries[key]
        text = localized_answer(entry, language)
        if key == "FAC-02" and language == "en":
            text = "Library hours and rules\n" + text + "\nThe handbook gives no exact opening or closing time."
        return text, linked_place_ids("", [entry]), key

    exact = exact_question(message)
    if exact:
        key, language = exact
        return answer(key)

    if re.fullmatch(r"(thanks( a lot)?|thank you|ty|shukriya|شکریہ)", q):
        return "You’re welcome. What else would you like to check?", [], None
    if re.fullmatch(r"(hi|hey|hello|help|what can you do|salam)", q):
        return "I’m UniBot. Ask about campus rules, your courses or directions. You can follow up in this chat.", [], None
    pick = re.fullmatch(r"(?:the |option |number )?(1|2|3|first|second|third)(?: one| please)?", q)
    if pick:
        i = ("1", "2", "3", "first", "second", "third").index(pick[1]) % 3
        if i < len(choices):
            return answer(choices[i])
        return "Which topic do you mean? Please name it so I can check the handbook.", [], None
    repeat = re.fullmatch(
        r"(?:(?:say|explain|repeat|translate|tell me) )?(?:(?:that|it|this) )?"
        r"(?:again|(?:in )?(roman urdu|urdu|english)(?: please)?|اردو میں)", q)
    if repeat:
        if not prior:
            return "Which rule would you like me to explain?", [], None
        language = {"roman urdu": "roman", "urdu": "ur", "english": "en"}.get(repeat[1], language)
        return answer(prior)
    if prior and re.fullmatch(
        r"(?:(?:and|but|so) )?(?:how (?:much(?: does it cost)?|long(?: does (?:it|that) take)?)"
        r"|what (?:does it cost|do i need|are the charges|are the fees|is the fee)"
        r"|where (?:do i (?:apply|go|submit it)|can i (?:apply|get it))"
        r"|when (?:can i apply|is the deadline)|tell me more|can you explain(?: that)?)", q
    ):
        entry = entries[prior]
        details = entry["answer"]
        if ("cost" in q or "much" in q or "fee" in q or "charges" in q) and not re.search(r"Rs\.|rupees|PKR|free of charge", details, re.I):
            return "The handbook doesn’t list a specific amount for that. Please confirm the current charges with the relevant office.", [], None
        if ("long" in q or "deadline" in q) and not re.search(r"\b(day|week|hour|month)s?\b", details, re.I):
            return "I don’t have a confirmed timeframe for that. Please check with the relevant office.", [], None
        return answer(prior)
    if re.fullmatch(r"(?:where (?:can|do) i (?:eat|have lunch|get food)|i(?:'m| am) hungry)", q):
        return "I can help you find a canteen. Pick one on the map to see the route.", ["cafe"], None
    if re.search(r"\b(lost|lose|replace|missing|stolen)\b", q) and re.search(r"\b(id|student card|card)\b", q):
        return "I couldn’t verify a student ID replacement fee or process in the handbook. Please check with the student desk.", [], None
    if re.search(r"\bc?gpa\b", q) and re.search(r"\b(calculat\w*|formula|compute\w*)\b", q):
        return "The handbook doesn’t specify the CGPA formula. Ask your department for the calculation or ask me for your recorded CGPA.", [], None
    if "attendance" in q and re.search(r"\b(75|relax\w*|exceptions?|concession)\b", q):
        return answer("ACP-06")
    if re.search(r"\b(absences?|absent|miss\w* class\w*)\b", q) and re.search(r"\b(medical|illness|sick|emergency)\b", q):
        return answer("ACP-03")
    if re.search(r"\blibrar(?:y|ies)\b", q) or (
        prior in {"FAC-01", "FAC-02", "FAC-03"} and
        re.search(r"\b(it|there|weekends?|sundays?|saturdays?|hours|timings|books?)\b", q)
        and not re.search(r"\b(hostel|exam|class|fee|attendance|transcript)\w*\b", q)
    ):
        if re.search(r"\b(lost|lose|damag\w*)\b", q) and "book" in q:
            return answer("FAC-03")
        if re.search(r"\b(open\w*|clos\w*|hours?|tim\w*|rules?|weekends?|\w+days?)\b", q):
            return answer("FAC-02")
    if prior in {"ACP-01", "ACP-02", "ACP-06"} and re.fullmatch(
        r"(?:what about |how about |and |any |are there any |can it be |is there an? )?"
        r"(?:75(?:%| percent)?(?: attendance)?|exceptions?|relax(?:ed|ation)?)", q
    ):
        return answer("ACP-06")
    if re.search(r"\b(medical|sick) leave\b", q):
        return answer("ACP-02")
    if q == "what about hostels":
        return answer("FAC-04")

    if prior in {"ACP-01", "ACP-02", "ACP-06"} and re.fullmatch(
        r"(?:what about |how about |and )?(?:\d{1,3})(?:%| percent)?(?: attendance)?", q
    ):
        return answer("ACP-01")
    plan = plan_reply(message)
    if plan["kind"] == "answer" and plan["entries"]:
        return answer(plan["entries"][0]["id"])
    near = _nearest(message)
    if near:
        return answer(near)
    if plan["kind"] == "clarify":
        text = clarification_text(message, plan["entries"])
        if language == "en" and plan["entries"]:
            text += "\nReply with a number to choose."
        return text, [], None
    return missing_handbook_answer(language), linked_place_ids(message, []), None
