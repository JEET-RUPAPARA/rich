# EC602 final project demonstration

Jeet Ashwinbhai Rupapara · Track 1 · [Rich issue #4255](https://github.com/Textualize/rich/issues/4255)

The final instructions require a video of six minutes or less showing the issue before and after, the new test, the tests running, and a few explained lines of code. The five-minute flow below fits that limit. Add the accessible recording link to `REPORT.md` after uploading the video. Email the project branch link to `jbc@bu.edu`, with the student on Cc, by December 10 at 11:59 p.m.

## Install and run

The verified environment is CPython 3.13.5 on macOS. Rich supports Python 3.13, so these commands select it explicitly instead of the repository's Python 3.15 development default.

```bash
git clone --branch fix-tab-width-measurement https://github.com/JEET-RUPAPARA/rich.git /tmp/ec602-rich-final
cd /tmp/ec602-rich-final
uv sync --locked --python 3.13
.venv/bin/python examples/tab_measurement_demo.py
.venv/bin/python -m pytest tests/test_tab_measurement.py -q
```

The demo should show matching measured and displayed widths of 10 and 6, the path on one table row, and the complete `fmt.Println("hello")` line. The focused suite has 26 passing cases.

## Show the failure before the fix

Commit `ad49bff5` contains the complete tests with the original implementation. This creates a separate checkout so both versions can be shown during the demo.

```bash
git worktree add --detach /tmp/ec602-rich-original ad49bff5
PYTHONPATH=/tmp/ec602-rich-original .venv/bin/python examples/tab_measurement_demo.py
PYTHONPATH=/tmp/ec602-rich-original .venv/bin/python -m pytest /tmp/ec602-rich-original/tests/test_tab_measurement.py -q
```

Expect widths of 4, a wrapped path, a clipped code line, and 17 failing cases with 9 passing cases. A failing command exits with status 1. Run the two commands in the first section again to show the repaired version.

## Full verification

Run from the checkout created above, whose full path has no spaces.

```bash
TERM=unknown .venv/bin/python -m pytest tests/ -q
.venv/bin/black --check .
.venv/bin/mypy -p rich --no-incremental
git diff --check
```

The full suite passes 982 cases and skips 25 in the verified environment. The existing log hyperlink snapshot can fail when test source paths contain spaces. For the original workspace location, use a temporary symlink to the checkout and give pytest the absolute test path through that symlink. This was verified with `/private/tmp/ec602-rich-baseline/tests/`.

## Five-minute presentation

1. **First minute.** Explain that Rich measures content before fitting a table or panel. A tab takes screen space when drawn but was counted as zero during measurement. Run the original demo.
2. **Second minute.** Run the focused tests against the original checkout. Explain one expected width and the failure `4 == 10`.
3. **Third minute.** Open `Text.__rich_measure__` and `Syntax.__rich_measure__`. Show how each reuses its rendering-time tab expansion. Explain the copy that preserves the original styled text.
4. **Fourth minute.** Run the repaired demo and focused suite. Show the complete path and code line. Mention inherited and custom tab sizes and the Unicode cases.
5. **Last minute.** Discuss the two decisions in `REPORT.md`, the full suite result, and the AI mistake found while diagnosing the baseline logging failure.

## Code questions to practice

- `\t` is a tab. With stops every eight columns, two letters followed by a tab need six spaces before the next letters.
- `Measurement.maximum` is the width the content needs to fit without wrapping.
- `self.tab_size is None` means to inherit the console's setting. The `or 8` fallback matches the existing renderer's behavior for zero.
- `self.copy()` allows expansion for measurement while preserving the original content and style positions.
- `expand_tabs()` already handles terminal cell widths, including wide characters and combining marks.
- `_process_code()` already prepares Syntax content for drawing, including tab expansion and optional dedenting. `_` discards its unused end-of-line flag.
- The tests that already passed check behavior such as preserved styles and explicit width limits. The failing tests establish the regression before the repair.
