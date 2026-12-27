"""Build HeavySet text imports from the numbered movements in workouts.toml."""

from __future__ import annotations

import html
import re
from pathlib import Path
from string import ascii_uppercase

DAYS = dict(zip("MO TU WE TH FR SA SU".split(), "Mon Tue Wed Thu Fri Sat Sun".split()))
# Keep coaching notes and alternate names out of exercise histories.
NAMES = {
    "Romanian deadlift (RDL)": "Romanian Deadlift",
    "Seated cable row / low row": "Seated Cable Row",
    "Chin-ups (palms toward you)": "Chin-Ups",
}


def movements(description: str) -> list[str]:
    block = description.strip().split("\n\n", 1)[0]
    lifts = []
    for index, line in enumerate(block.splitlines(), 1):
        match = re.fullmatch(rf"{index}\.\s+([^,]+)", line)
        if not match:
            raise ValueError(f"Invalid numbered exercise for HeavySet: {line!r}")
        name = match[1].strip()
        if not name or "://" in name or "@" in name:
            raise ValueError("Expected an exercise name in the first paragraph")
        lifts.append(NAMES.get(name, name.title()))
    if not 1 <= len(lifts) <= len(ascii_uppercase):
        raise ValueError("HeavySet needs between 1 and 26 exercises")
    return lifts


def routines(events: list[dict]):
    """Combine identical days, keeping each leg-day option independently runnable."""
    grouped = {}
    lifting = [event for event in events if "LIFTING" in event["categories"]]
    for event in sorted(lifting, key=lambda e: list(DAYS).index(e["day"])):
        name = event["summary"]
        lifts = movements(event["description"])
        if len(name.splitlines()) != 1 or not name.strip() or "://" in name:
            raise ValueError("Invalid routine title")
        variants = [(name, lifts)]
        if lifts[0] == "Squat Or Leg Press (Choose One)":
            variants = [(f"{name} ({choice})", [choice, *lifts[1:]])
                        for choice in ("Squat", "Leg Press")]
        for title, exercises in variants:
            if any("choose one" in lift.lower() for lift in exercises):
                raise ValueError("Split new exercise choices into separate routines")
            key = title, tuple(exercises)
            grouped.setdefault(key, []).append(DAYS[event["day"]])

    if not grouped:
        raise ValueError("No lifting events for HeavySet")
    for (name, lifts), days in grouped.items():
        label = " + ".join(days)
        lines = [f"## {label} - {name}"]
        lines.extend(f"{letter}. {lift}" for letter, lift in zip(ascii_uppercase, lifts))
        yield label, name, lifts, "\n".join(lines)


def write_heavyset(public: Path, events: list[dict]) -> None:
    target = public / "heavyset"
    target.mkdir(exist_ok=True)
    items = []
    texts = []
    for days, title, lifts, text in routines(events):
        texts.append(text)
        exercises = "".join(f"<li>{html.escape(lift)}</li>" for lift in lifts)
        items.append(f"""
        <li class="routine">
          <span class="days">{html.escape(days)}</span>
          <div><h2>{html.escape(title)}</h2><ul>{exercises}</ul></div>
          <button data-copy="{html.escape(text, quote=True)}"
                  aria-label="Copy {html.escape(days)} {html.escape(title)}">
            <svg aria-hidden="true"><use href="#copy"/></svg><span>Copy</span>
          </button>
        </li>""")
    template = Path(__file__).with_name("heavyset.html").read_text(encoding="utf-8")
    page = template.replace("<!-- ROUTINES -->", "".join(items))
    (target / "index.html").write_text(page, encoding="utf-8")
    (target / "routines.txt").write_text("\n\n".join(texts) + "\n", encoding="utf-8")
