#!/usr/bin/env python3
"""Check the six-day rotation, back-day extension, and stable subscriptions."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from html import unescape
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
FILES = {"lifting.ics": 7, "cardio.ics": 0, "workouts.ics": 7}
SPLIT = {
    0: "Chest",
    1: "Legs",
    2: "Shoulders",
    3: "Back",
    4: "Arms",
    5: "Legs",
    6: "Swim",
}
EVENT_IDS = {
    0: "upper-a",
    1: "lower-a",
    2: "wednesday-choice",
    3: "upper-b",
    4: "lower-b",
    5: "saturday-long-run",
    6: "sunday-swim",
}
LIFTS = {
    "Chest": ("Flat bench press", "Incline dumbbell press"),
    "Legs": ("Squat or leg press (choose one)", "Romanian deadlift (RDL)"),
    "Shoulders": ("Overhead press", "Wide-grip cable upright row"),
    "Back": ("Pull-ups", "Seated cable row / low row", "Back extensions"),
    "Arms": ("Chin-ups (palms toward you)", "Close-grip bench press"),
}
LOG_FORM_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSdow-9RJsW8BFIKvPCnewVOcb3cKO0uLMo1UWAcH5WPHzpDcg/"
    "viewform?usp=publish-editor"
)


def validate_description(description: str, workout: str, label: str) -> None:
    notes = re.sub(
        r"\\([nN,;\\])",
        lambda match: "\n" if match.group(1) in ("n", "N") else match.group(1),
        description,
    )
    lifts = LIFTS[workout]
    prefix = "\n".join(f"{index}. {lift}" for index, lift in enumerate(lifts, start=1))
    assert notes.startswith(f"{prefix}\n\n"), (
        f"{label}: put the selected movements first"
    )
    assert len(re.findall(r"^\d+\.\s+", notes, re.M)) == len(lifts), (
        f"{label}: expected exactly {len(lifts)} numbered movements"
    )
    repetition = "three movements" if workout == "Back" else "two lifts"
    assert f"Repeat these same {repetition} every week. Choose your sets and reps." in notes, (
        f"{label}: missing weekly repetition and flexible set/rep guidance"
    )
    assert not re.search(r"^(Weights|DB only|KB only)\s*$", notes, re.M), (
        f"{label}: obsolete equipment paths remain"
    )
    assert not re.search(
        r"\b\d+\s*[x×]\s*\d+|\b\d+(?:\s*[-–]\s*\d+)?\s*(?:sets?|reps?)\b",
        notes,
        re.I,
    ), f"{label}: sets and reps should be flexible"
    assert not any(text in notes for text in (
        "Progress each path", "Crunches:", "Week 4:", "weighted crunch",
        "rope cable crunch", "Pick one path.",
    )), f"{label}: obsolete accessory or progression instructions remain"
    assert notes.count("Log workout:") == 1, f"{label}: expected one logging link"
    assert notes.endswith(f"Log workout:\n{LOG_FORM_URL}"), (
        f"{label}: changed or missing workout logging URL"
    )


def events_in(text: str) -> list[dict[str, str]]:
    unfolded = re.sub(r"\r?\n[ \t]", "", text)
    events = []
    for block in re.findall(r"BEGIN:VEVENT\r?\n(.*?)END:VEVENT", unfolded, re.S):
        fields = {}
        for line in block.splitlines():
            if ":" in line:
                name, value = line.split(":", 1)
                fields[name] = value
        events.append(fields)
    return events


def validate_heavyset() -> None:
    directory = PUBLIC / "heavyset"
    page = (directory / "index.html").read_text(encoding="utf-8")
    text = (directory / "routines.txt").read_text(encoding="utf-8")
    buttons = [unescape(value) for value in re.findall(r'data-copy="([^"]+)"', page)]
    assert "\n\n".join(buttons) + "\n" == text, "HeavySet copy buttons disagree with text file"
    assert 'href="heavyset/"' in (PUBLIC / "index.html").read_text(encoding="utf-8")
    assert "docs.google.com" not in page and "http" not in text
    assert len(buttons) == 6, "Expected four single days plus two shared leg choices"
    titles = []
    for block in buttons:
        title, *lifts = block.splitlines()
        titles.append(title)
        assert title.startswith("## ")
        assert len(lifts) == (3 if title == "## Thu - Back" else 2)
        for group, line in zip("ABC", lifts):
            assert line.startswith(f"{group}. ") and "," not in line
    assert len(set(titles)) == len(titles)
    for choice in ("Squat", "Leg Press"):
        assert f"## Tue + Sat - Legs ({choice})\nA. {choice}\nB. Romanian Deadlift" in buttons
    assert "## Thu - Back\nA. Pull-Ups\nB. Seated Cable Row\nC. Back Extensions" in buttons
    assert "Swim" not in text and "choose one" not in text.lower()
    print(f"OK public/heavyset/: {len(buttons)} lifting routines")


def main() -> None:
    validate_heavyset()
    active_feeds = {}
    for filename, expected_count in FILES.items():
        text = (PUBLIC / filename).read_text(encoding="utf-8")
        assert text.startswith("BEGIN:VCALENDAR"), f"{filename}: missing calendar start"
        assert "END:VCALENDAR" in text, f"{filename}: missing calendar end"
        assert "DTSTART;TZID=" not in text, f"{filename}: DTSTART should be floating"
        assert "BEGIN:VTIMEZONE" not in text, f"{filename}: should not include VTIMEZONE"

        events = events_in(text)
        assert len(events) == expected_count, f"{filename}: expected {expected_count} events"
        days = set()
        uids = set()
        for event in events:
            start = datetime.strptime(event["DTSTART"], "%Y%m%dT%H%M%S")
            end = datetime.strptime(event["DTEND"], "%Y%m%dT%H%M%S")
            day = start.weekday()
            assert day in SPLIT, f"{filename}: unexpected workout day"
            first_date = (
                date(2026, 9, 14) + timedelta(days=day)
                if day < 5 else date(2026, 11, 21) + timedelta(days=day - 5)
            )
            assert start.date() == first_date, (
                f"{filename}: wrong first occurrence"
            )
            assert start.hour == 6 and start.minute == 15, f"{filename}: not 6:15 AM"
            assert end - start == timedelta(minutes=30), (
                f"{filename}: {SPLIT[day]} should be 30 minutes"
            )
            assert event["SUMMARY"] == SPLIT[day], f"{filename}: wrong workout title"
            assert event["RRULE"] == "FREQ=WEEKLY", f"{filename}: not recurring"
            assert int(event["SEQUENCE"]) >= 15, f"{filename}: stale update sequence"
            assert "Pick one path. 30 min. Working sets:" not in event["DESCRIPTION"], (
                f"{filename}: removed introductory header remains"
            )
            if day < 6:
                validate_description(
                    event["DESCRIPTION"], event["SUMMARY"],
                    f"{filename}: {event['SUMMARY']}",
                )
                assert event["CATEGORIES"] == f"FITNESS,LIFTING,{SPLIT[day].upper()}", (
                    f"{filename}: wrong lifting categories"
                )
                assert event["LOCATION"] == "Gym", f"{filename}: lifting location should be Gym"
            else:
                assert "Log workout:" not in event["DESCRIPTION"], (
                    f"{filename}: swim should not include the lifting log link"
                )
                assert event["CATEGORIES"] == "FITNESS,CARDIO,SWIMMING", (
                    f"{filename}: changed swim categories"
                )
                assert event["LOCATION"] == "Pool", f"{filename}: changed swim location"
            feed_id = "all" if filename == "workouts.ics" else "lifting"
            expected_uid = f"{feed_id}-{EVENT_IDS[day]}@workout-calendar.rowlandpettit"
            assert event["UID"] == expected_uid, f"{filename}: changed subscription UID"
            assert event["UID"] not in uids, f"{filename}: duplicate UID"
            days.add(day)
            uids.add(event["UID"])
        if expected_count:
            assert days == set(SPLIT), f"{filename}: missing workout day"
            active_feeds[filename] = {
                event["DTSTART"]: {key: value for key, value in event.items() if key != "UID"}
                for event in events
            }
        print(f"OK public/{filename}: {expected_count} floating events")
    assert active_feeds["lifting.ics"] == active_feeds["workouts.ics"], (
        "Active feeds disagree on workout content or schedule"
    )


if __name__ == "__main__":
    main()
