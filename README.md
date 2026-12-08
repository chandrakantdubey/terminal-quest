# Terminal Quest: Production Is Down

**A sarcastic, choice-driven Python CLI adventure for MLH Global Hack Week: Open Source Week.**

It is Friday evening. You are on call. Checkout is timing out, a Kubernetes pod is crash-looping, and the dashboard has chosen optimism. Try to make it through ten incident decisions, keep production alive, and leave your engineering reputation with enough health to attend the postmortem.

## Requirements

- Python 3.10 or newer
- No third-party packages
- A terminal (colors turn off for redirected output or when `NO_COLOR` is set; use `--no-color` to disable them explicitly)

## Install and run

```bash
cd terminal-quest
python3 main.py
```

Or launch without ANSI colors:

```bash
python3 main.py --no-color
```

No install step or virtual environment is required. The game uses only the Python standard library.

## Gameplay

From a local checkout, choose **Start a new incident**, select Easy, Normal, or Hard, then answer each scenario with **A**, **B**, or **C** (case-insensitive). Type `?` during a decision for help, or choose Help from the menu. Your choices change four things:

- **Server health** — how close the service is to falling over
- **Time** — remaining Friday-evening incident minutes
- **Engineering reputation** — the team's confidence that you will not delete the namespace
- **Score** — points for sound incident response, with deductions for chaos

The game has ten incidents: alert triage, a bad deployment, Kubernetes, database saturation, a memory leak, DNS, an expired certificate, a queue backlog, disk pressure, and a cache stampede. A run can end early if health, reputation, or time reaches zero. Choices influence your resources and ending; rolling back the bad deployment can unlock a distinct rollback ending. All seven endings are reachable through normal play. Finish a run to replay at another difficulty, or press **Ctrl-C** to end cleanly. Replay prompts accept `Y` or `N`; pressing Enter starts another run.

### Example

```text
INCIDENT 2/10 · The Commit That Looked Fine Locally
A release went out eleven minutes ago. Its author wrote 'tiny refactor'...

  A) Roll back the release and compare error rates
  B) Hot-patch forward with a reviewed one-line fix
  C) Ship another change directly to production
Your move [A/B/C]> a
→ The old version returns. The diff contains a 'temporary' feature flag from March.
```

## Architecture

```text
main.py             CLI menu, input validation, game and replay loops
game_logic.py       Difficulty, game state, choice application, score, endings
story.py            Incident choices and ending text
terminal_ui.py      ASCII title, ANSI colors, meters, and terminal rendering
tests/              unittest coverage for game rules and CLI interaction
```

The game has no runtime dependencies outside Python's standard library. Story content uses immutable dataclasses; the mutable `GameState` tracks resource levels, score, decision count, and whether you rolled back. Rendering functions accept an output function, keeping terminal presentation separate from state changes and making CLI output straightforward to test.

## Tests

Run the unit tests with:

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs this same command on pushes and pull requests using Python 3.10 and 3.12.

## Credits

Built for **MLH Global Hack Week: Open Source Week**. **GitHub Copilot** is credited as the AI coding assistant used in creating this project.

## License

Released under the MIT License. See [LICENSE](LICENSE).
