# Rowland Fitness Calendar

Two lifts per workout, with back extensions as a third movement on back day.
Repeat the same six-day lifting rotation every week.

## Weekly plan

| Day | Focus | Movements | Purpose |
| --- | --- | --- | --- |
| Monday | Chest | Flat bench press + incline dumbbell press | Two pressing angles: flat and incline |
| Tuesday | Legs | Squat or leg press (choose one) + Romanian deadlift (RDL) | Knee-dominant lift + hip hinge |
| Wednesday | Shoulders | Overhead press + wide-grip cable upright row | Overhead pressing + side delts and traps |
| Thursday | Back | Pull-ups + seated cable row / low row + back extensions | Vertical pull + horizontal pull + back extensions |
| Friday | Arms | Chin-ups (palms toward you) + close-grip bench press | Biceps-focused pull + triceps-focused press |
| Saturday | Legs | Squat or leg press (choose one) + Romanian deadlift (RDL) | Repeat Tuesday's pair |

Go to the gym, warm up, and do the listed movements. Choose your sets and reps, keep
your reps controlled, and log what you do. Keep returning to the same movements
each week. Both leg days are **squat OR leg press, then RDLs**: two lifts total.

Each lifting event starts with its numbered movements: two on most days and three
on back day, followed by a short explanation and the existing Google Form logging
link. There are no prescribed
set/rep counts or additional exercises beyond the listed movements.

The six lifting sessions run 6:15–6:45 AM. Sunday remains Swim, 6:15–6:45 AM.
All use local floating time, including when traveling. Saturday's existing
calendar slot now contains Legs in place of Long Run.

## Subscribe

- Lifting: `webcal://rowlandpettit.com/workout-calendar/lifting.ics`
- Combined: `webcal://rowlandpettit.com/workout-calendar/workouts.ics`

Both active feeds contain the same seven workouts. Subscribe to only one.
The existing lifting.ics URL also carries the weekend sessions so current subscribers receive the full week without changing subscriptions.
The retired cardio feed stays published empty for existing subscribers.

## HeavySet

Open [Weekly lifts](https://rowlandpettit.com/workout-calendar/heavyset/) on iPhone
and tap **Copy for HeavySet**. In HeavySet, open **Routines → Import**, review
the text, tap **Import** again and choose a folder. HeavySet Advanced is required
to perform an imported routine. See the [import guide](https://heavyset.app/help/import-export/import-export-plain-text).

The calendar build generates the [plain text plan](https://rowlandpettit.com/workout-calendar/heavyset/routines.txt)
from the numbered movements in each lifting event. Keep those lines first,
separated from the rest of the notes by a blank line. Both leg days share
two choices. Pick one routine per session. The Sunday swim stays on the calendar.

GitHub updates the page on each successful deployment. HeavySet keeps its own
copy. Import once and reuse the routines. For changes, copy just the affected
routine and check for duplicates in HeavySet. The page never reads workout logs.

## Edit and publish

Edit `workouts.toml` for titles, days, start times, durations, or notes.
Keep existing event IDs, feed IDs, namespace, and recurrence anchors stable so calendar
clients update existing series. Increase `settings.sequence` when publishing edits.
The legacy `saturday-long-run` ID is deliberately retained for Saturday Legs so
subscribers receive an update to the existing series instead of a duplicate.

```bash
make validate
```

This generates `public/lifting.ics`, `public/cardio.ics`, `public/workouts.ics`,
and the subscription page, then checks the six-day split, selected movements,
logging links, and stable subscription identities.
Generated files are not tracked in git.

Push to `main` to generate, validate, and deploy through GitHub Actions to GitHub Pages.
Apple Calendar refreshes on its own schedule; the feeds request hourly refresh.
