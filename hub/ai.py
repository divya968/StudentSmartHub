"""AI helpers.

Every feature has an offline fallback, so the app works without any API key.
Set ANTHROPIC_API_KEY (and optionally ANTHROPIC_MODEL) to switch on Claude-powered answers.
"""
import json
import random
import re
import urllib.request
from collections import Counter, defaultdict

from django.conf import settings

API_URL = "https://api.anthropic.com/v1/messages"
MAX_INPUT_CHARS = 8000

STOPWORDS = set("""a an the and or but if then else of in on at to for from by with without about as is are was were be been being
this that these those it its into over under than so such not no nor can could should would will shall may might must do does did
have has had having he she they we you i your their our his her them us also more most other some any each very just which who whom
what when where why how all both few many much own same too only again further once here there""".split())


class AIError(Exception):
    pass


def ai_available():
    return bool(getattr(settings, "ANTHROPIC_API_KEY", ""))


def _claude(system, prompt, max_tokens=1200):
    if not ai_available():
        raise AIError("AI key not configured")
    body = json.dumps({
        "model": settings.ANTHROPIC_MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": prompt[: MAX_INPUT_CHARS + 2000]}],
    }).encode()
    req = urllib.request.Request(API_URL, data=body, headers={
        "content-type": "application/json",
        "x-api-key": settings.ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
    })
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = json.load(resp)
    except Exception as exc:  # network / HTTP / JSON problems
        raise AIError(str(exc))
    text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    if not text.strip():
        raise AIError("Empty AI response")
    return text.strip()


# ------------------------------------------------------------------ text utils
def _sentences(text):
    text = re.sub(r"[*#`]{1,3}", "", text)  # drop Markdown markers
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip(" -*•\t") for p in parts if len(p.split()) >= 4]


def _words(sentence):
    return [w for w in re.findall(r"[A-Za-z][A-Za-z\-']+", sentence.lower()) if w not in STOPWORDS and len(w) > 2]


def _keywords(sentence):
    return [w for w in re.findall(r"[A-Za-z][A-Za-z\-]{4,}", sentence) if w.lower() not in STOPWORDS]


# ------------------------------------------------------------------ summary
def summarize(text, sentences=5):
    text = (text or "")[:MAX_INPUT_CHARS]
    if ai_available():
        try:
            out = _claude(
                "You are a study assistant. Summarise the student's notes as 4-7 short bullet points "
                "(start each with '- '). Keep facts accurate; do not add information not in the notes.",
                text, 600)
            return {"text": out, "mode": "ai"}
        except AIError:
            pass
    sents = _sentences(text)
    if not sents:
        return {"text": "Not enough text to summarise.", "mode": "offline"}
    freq = Counter(w for s in sents for w in _words(s))
    scored = [(sum(freq[w] for w in _words(s)) / (len(_words(s)) + 3), i, s) for i, s in enumerate(sents)]
    top = sorted(scored, reverse=True)[:sentences]
    top.sort(key=lambda t: t[1])
    return {"text": "\n".join(f"- {s}" for _, _, s in top), "mode": "offline"}


# ------------------------------------------------------------------ quiz
def _cloze_quiz(text, n, rng):
    sents = [s for s in _sentences(text) if 6 <= len(s.split()) <= 35]
    pool = list({w.lower(): w for s in sents for w in _keywords(s)}.values())
    quiz = []
    rng.shuffle(sents)
    for s in sents:
        kws = _keywords(s)
        if not kws:
            continue
        answer = max(kws, key=len)
        distractors = [w for w in pool if w.lower() != answer.lower()]
        rng.shuffle(distractors)
        fillers = ["process", "system", "function", "variable", "network", "method"]
        options = distractors[:3] + [f for f in fillers if f.lower() != answer.lower()]
        options = list(dict.fromkeys(options))[:3] + [answer]
        rng.shuffle(options)
        quiz.append({
            "q": re.sub(re.escape(answer), "_____", s, count=1, flags=re.I),
            "options": options,
            "answer": options.index(answer),
            "explain": s,
        })
        if len(quiz) >= n:
            break
    return quiz


def make_quiz(text, n=5):
    text = (text or "")[:MAX_INPUT_CHARS]
    n = max(1, min(int(n), 10))
    if ai_available():
        try:
            out = _claude(
                "You write multiple-choice quizzes from study notes. Reply with ONLY a JSON array. "
                'Each item: {"q": str, "options": [4 strings], "answer": index 0-3, "explain": short str}. '
                "Questions must be answerable from the notes.",
                f"Create {n} questions from these notes:\n\n{text}", 1500)
            match = re.search(r"\[.*\]", out, re.S)
            items = json.loads(match.group(0)) if match else []
            clean = []
            for it in items:
                if (isinstance(it, dict) and isinstance(it.get("options"), list) and len(it["options"]) >= 2
                        and isinstance(it.get("answer"), int) and 0 <= it["answer"] < len(it["options"])):
                    clean.append({"q": str(it.get("q", "")), "options": [str(o) for o in it["options"]],
                                  "answer": it["answer"], "explain": str(it.get("explain", ""))})
            if clean:
                return {"questions": clean[:n], "mode": "ai"}
        except (AIError, ValueError):
            pass
    return {"questions": _cloze_quiz(text, n, random.Random(len(text))), "mode": "offline"}


# ------------------------------------------------------------------ flashcards
_TERM = re.compile(r"^\s*[-*•\d.)]*\s*([^:–—\-\n]{2,60}?)\s*[:–—-]\s+(.{6,})$")


def make_flashcards(text, limit=15):
    text = (text or "")[:MAX_INPUT_CHARS]
    if ai_available():
        try:
            out = _claude(
                "Create revision flashcards from the notes. Reply with ONLY a JSON array of "
                '{"q": str, "a": str} objects. Keep answers under 30 words.',
                f"Make up to {limit} flashcards:\n\n{text}", 1500)
            match = re.search(r"\[.*\]", out, re.S)
            items = json.loads(match.group(0)) if match else []
            cards = [(str(i["q"]), str(i["a"])) for i in items if isinstance(i, dict) and i.get("q") and i.get("a")]
            if cards:
                return {"cards": cards[:limit], "mode": "ai"}
        except (AIError, ValueError, KeyError):
            pass
    cards = []
    for line in text.splitlines():
        m = _TERM.match(line)
        if m:
            cards.append((f"What is {m.group(1).strip()}?", m.group(2).strip()))
    if not cards:  # no 'term: definition' lines -> fall back to fill-in-the-blank cards
        for item in _cloze_quiz(text, limit, random.Random(7)):
            cards.append((item["q"], item["options"][item["answer"]]))
    return {"cards": cards[:limit], "mode": "offline"}


# ------------------------------------------------------------------ PYQ prediction (local statistics)
def predict_pyq(queryset, limit=8):
    """Rank topics by how likely they are to appear again, based on past papers."""
    groups = defaultdict(list)
    for q in queryset:
        key = (q.subject.strip().lower(), q.topic.strip().lower())
        groups[key].append(q)
    if not groups:
        return []
    latest = max(q.year for items in groups.values() for q in items)
    rows = []
    for (subject, topic), items in groups.items():
        years = sorted({q.year for q in items})
        important = sum(1 for q in items if q.is_important)
        avg_marks = sum(q.marks for q in items) / len(items)
        gap = latest - years[-1]
        score = len(items) * 3 + len(years) * 2 + important * 2 + min(avg_marks / 5, 3) + (2 if gap >= 1 else 0)
        reasons = [f"asked {len(items)}x in {len(years)} year(s)"]
        if important:
            reasons.append("marked important")
        if gap >= 1:
            reasons.append(f"not seen since {years[-1]} - 'due' again")
        rows.append({"subject": items[0].subject, "topic": items[0].topic, "score": score,
                     "reason": ", ".join(reasons), "years": years})
    rows.sort(key=lambda r: -r["score"])
    top = rows[:limit]
    best = top[0]["score"] or 1
    for r in top:
        r["priority"] = max(10, round(r["score"] * 100 / best))
    return top


# ------------------------------------------------------------------ chat
def _search_notes(question, notes, k=3):
    q_words = set(_words(question))
    scored = []
    for n in notes:
        hay = set(_words(f"{n.title} {n.subject} {n.tags} {n.content}"))
        overlap = len(q_words & hay)
        if overlap:
            scored.append((overlap, n))
    scored.sort(key=lambda t: -t[0])
    return [n for _, n in scored[:k]]


def chat(question, notes):
    question = (question or "").strip()[:1000]
    if not question:
        return {"answer": "Ask me something about your studies!", "mode": "offline"}
    related = _search_notes(question, notes)
    if ai_available():
        try:
            context = "\n\n".join(f"[{n.title} - {n.subject}]\n{n.content[:1500]}" for n in related) or "(no matching notes)"
            out = _claude(
                "You are a friendly study tutor inside a student app. Explain clearly and briefly. "
                "If the student's notes are relevant, use them and mention the note title.",
                f"Student's notes:\n{context}\n\nQuestion: {question}", 900)
            return {"answer": out, "mode": "ai", "sources": [n.title for n in related]}
        except AIError:
            pass
    if related:
        parts = []
        for n in related:
            sents = _sentences(n.content)
            q_words = set(_words(question))
            best = sorted(sents, key=lambda s: -len(q_words & set(_words(s))))[:2]
            parts.append(f"From your note '{n.title}': " + " ".join(best or [n.content[:200]]))
        return {"answer": "\n\n".join(parts) +
                "\n\n(Offline mode - add an ANTHROPIC_API_KEY to get full AI explanations.)",
                "mode": "offline", "sources": [n.title for n in related]}
    return {"answer": "I couldn't find anything about that in your notes. Add notes on this topic, "
                      "or set an ANTHROPIC_API_KEY to enable the full AI tutor.", "mode": "offline", "sources": []}
