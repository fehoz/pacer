# pacer
Thirty seconds hard, fifteen seconds easy, six times over: pacer is the interval workout timer that counts down for you, in colour, with a beep at every change of phase.


## Screen tour

Top left, four boxes set the shape of a session. Warm-up is optional and can be zero. Work and rest are in seconds. Rounds is a count from 1 to 99. Under them sits the preset drop-down with a Save preset button and a Delete button. The big middle of the window is a coloured band naming the current phase, a very large clock counting down, and a line reading something like "Round 3 of 6 | 02:15 remaining".

Colours: yellow for warm-up, red for work, green for rest, blue when finished and grey when idle. The idea is that you can see the phase from across the room without reading it.

## A session, step by step

1. Enter your numbers or choose a preset.
2. Press Space (or click Start / Pause). The schedule is built: warm-up first if any, then work, rest, work, rest and so on.
3. The final round has no rest after it, since there is nothing left to recover for.
4. At every boundary the window bell rings once, including the finish.
5. Pause freezes the clock. Press Space again and it carries on from the same second.
6. Skip jumps to the next phase. Reset throws the session away and returns to idle.

## Presets

Two examples are present the first time you run it: Tabata (10 s warm-up, 20 s work, 10 s rest, 8 rounds) and Quick HIIT (5, 30, 15, 6). To make your own, fill in the boxes, press Save preset, and type a name. Reusing a name overwrites it. Choosing a preset from the list loads its numbers and resets the timer. Delete removes the one that is currently chosen.

Presets are kept as JSON at `~/.config/pacer/presets.json`, or `%APPDATA%\pacer\presets.json` on Windows. The file is plain and human-editable. If it contains broken entries, those are skipped, and if it cannot be read at all, the two examples come back.

## Getting started

Requirements: Python 3.8+, tkinter included. In the app folder:

    python3 app.py

Or from the release file:

    python3 pacer.pyz

## Shortcuts

- **Space**: start or pause
- **N**: next phase
- **R**: reset
- **Ctrl+S** or **Cmd+S**: save the current numbers as a preset

Space, N and R are ignored while the cursor is in one of the number boxes or the preset list, so typing a value never triggers a command. Click on the background of the window first if a key seems dead.

## Input checks

Every value must be a whole number. Warm-up and rest may be zero, work must be at least one second, and no phase can exceed 3600 seconds. Anything else gives a red message under the buttons and the timer does not start. Changing numbers in the middle of a session has no effect until the next start, because the schedule is fixed when you press the button the first time.

## Limits you should know about

- The timer ticks from the toolkit's one-second scheduler. Over a long session it can drift by a second or two, and a heavily loaded machine will drift more. Fine for exercise, not a lab instrument.
- The sound is the system bell. On some systems it is silent or disabled, and there is no volume setting or custom sound.
- There is no countdown from three in the last seconds of a phase, no voice, and no support for different work lengths per round.
- Closing the window stops the timer. There is no tray icon or background mode.
- Presets store the four numbers only, not a name for each exercise.

## Questions

**Does the clock keep running if I switch to another app?**
Yes, as long as the window is open, even if minimised. The bell might not be audible on every platform when the window is in the background.

**Can I change the colours?**
They live in a small dictionary at the top of the App class in app.py.

**Why does a one-round session have no rest?**
There is no rest after the last work period by design.

## Ideas

Per-round or ramped durations, a last-three-seconds tick, custom sounds, and a log of completed sessions.

## Some starting points

These are only suggestions. Adjust them to your own fitness and check with a doctor if you have any health concerns.

| Name | Warm-up | Work | Rest | Rounds |
| --- | --- | --- | --- | --- |
| Tabata classic | 10 | 20 | 10 | 8 |
| Beginner intervals | 60 | 30 | 60 | 6 |
| Plank holds | 5 | 45 | 15 | 4 |
| Study sprints | 0 | 1500 | 300 | 4 |
| Stretch routine | 0 | 40 | 5 | 10 |

The study sprint row shows that nothing in the timer is exercise specific. Anything that alternates between two kinds of period fits: cooking steps, speaking practice, language drills, or a Pomodoro-style work and break loop.

## How the schedule works inside

Before the clock starts, the four values are turned into a list of phases. Each phase carries a label, a length in seconds and a round number. Starting the timer walks the list, subtracting one second per tick. The remaining total shown in the info line is the sum of the lengths of all phases still ahead, minus what has already elapsed in the current one.

That is why Skip never lands in an odd state: on a running timer it simply zeroes the current phase so that the next tick moves on, and on a paused timer it moves to the following phase directly and shows it. If you skip past the last phase the session ends and the blue Done band appears.

## Troubleshooting

- *Nothing happens on Space.* Probably the keyboard cursor is inside a box. Click an empty part of the window.
- *The start button shows a red message.* Read it; it names the field that failed. The message disappears the next time a start succeeds.
- *I saved a preset but it is not in the list.* The list is sorted alphabetically, not by the time of saving.
- *The presets file is gone.* Deleting every preset leaves an empty list, and the file is rewritten as such. Removing the file itself brings back the two examples.

## Platform remarks

On macOS the bell can be muted by the system sound settings. On Linux under Wayland some compositors ignore it. If you rely on audible cues, test them before a workout, and keep the coloured band in view as a backup.

MIT, see LICENSE.
