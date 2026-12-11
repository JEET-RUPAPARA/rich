# Correct tab widths in Rich tables and code panels

**Jeet Ashwinbhai Rupapara · EC602 Design by Software · Fall 2026**  
Track 1 · Solo project · December 10, 2026

## Video demonstration

[Watch the recorded demonstration (5 minutes 55 seconds)](https://drive.google.com/file/d/1iIRs-8CScjiVg7XmMmjwq6oTsCPr0oRo/view?usp=sharing). The Google Drive file is shared with `jbc@bu.edu` as a viewer. The recording shows the original bug, a failing regression test, the measurement changes, the corrected output, and the passing tests. If Drive's streaming preview is still processing, the original video can be downloaded from the same link.

## Work completed

This project addresses Rich issue #4255. Rich measures text before choosing the size of a table cell or fitted panel. The original `Text` and `Syntax` measurements counted tabs as zero-width, while their renderers expanded tabs into spaces. A table could wrap a path, and a fitted code panel could clip a line even with room available. The reproduction uses an 80-column console and needs no external files. [Original issue](https://github.com/Textualize/rich/issues/4255)

The starting point was upstream commit `3a109ccdffe5b2d0e30684a304fbd388e99ce57b`. For `Text("ab\tcd")`, it reported four columns while the displayed text occupied ten with eight-column tab stops. The table split `path` from `/usr/bin`. The code panel clipped `fmt.Println("hello")` after `hel`. The repaired version reports ten columns with tab size eight and six with tab size four. Both displayed examples now fit their complete content.

The implementation changes two measurement methods. `Text.__rich_measure__` expands tabs on a copy using the text's own tab size or the console's setting. `Syntax.__rich_measure__` measures code after the same preparation used for rendering. The repository includes 26 regression and compatibility cases, a changelog entry, and a runnable demonstration. `DEMO.md` gives installation, test, and presentation commands.

The functional scope covers plain text, highlighted code, inherited and explicit tab settings, wide characters, combining accents, preserved text and styles, and panel width limits. Validation was performed on CPython 3.13.5 and macOS. Validation on other Python versions and operating systems remains undone. The submitted work is the project branch of my fork. An upstream pull request and maintainer acceptance remain outside the completed work.

## Two design decisions

### Reuse Text's expansion and measure a copy

One choice was to calculate tab widths with a new counter or apply Python's string expansion directly. Another was to use Rich's existing `Text.expand_tabs()` method. A tab advances to the next tab stop, so the required number of spaces depends on the preceding displayed width. Rich already accounts for wide characters and combining accents when expanding `Text` for the terminal.

I chose the existing method to keep measurement consistent with that behavior. Since it changes the object it operates on, measurement first copies the `Text`. This avoids modifying the original content and the positions of its style spans merely to ask its width. A test snapshots the string, spans, style, and tab setting before measurement and checks them afterward. Separate cases verify custom settings and the fallback to the console's tab size. The zero setting follows the renderer's existing fallback to eight.

### Share Syntax's preparation with rendering

For `Syntax`, one choice was to add `.expandtabs(self.tab_size)` directly to its measurement method. Another was to call the existing `_process_code()` routine that prepares code for rendering. That routine handles tab expansion and the optional `dedent` setting, which removes shared leading indentation.

I chose `_process_code()` because measuring the prepared code follows both settings in the same order as rendering. Its first return value records whether the input ended in a newline. Measurement needs only the prepared string, so it discards that flag. The existing measurement logic then adds line-number and padding space. Tests compare tabbed code with equivalent spaced code and cover padding, line numbers, explicit code width, and dedenting. This also corrects measurement of removed indentation when `dedent=True`.

## Verification and results

The unmodified upstream suite passed 956 cases and skipped 25 after resolving an environment issue. In the workspace's original path, one logging snapshot failed because the full test filename contained spaces and the expected file hyperlinks were absent. Running that same test through a temporary path without spaces passed. The complete suite then passed through that path as well. Source code and snapshot expectations were preserved during this check.

The first 20 project cases produced 13 failures on the original implementation. Six further compatibility cases brought the final test file to 26 cases. Commit `ad49bff5` preserves the complete test file on the original implementation. Running it in a separate checkout produced **17 failed, 9 passed**, including the wrong text widths and the visible table and panel failures. With the repair, all **26 passed**. The final complete suite reports **982 passed, 25 skipped**. Black formatting and mypy also pass. All test counts describe local runs, and the skipped cases are reported as skipped.

## AI use and individual contribution

Jeet Ashwinbhai Rupapara is the sole student submitting this project. OpenAI Codex assisted with the proposal, environment setup, tests, implementation, and report. The student selected the project through discussion and requested each stage. The code, tests, and prose were generated with AI assistance. The student's final review, ability to explain every submitted line, and recorded video demonstration remain personal responsibilities.

| Stage | AI assistance | What was checked |
| --- | --- | --- |
| Proposal | Read the issue and prepared the scope | Reproduced the table and panel examples on upstream code |
| Setup | Installed the locked environment and ran tests | Identified and isolated the path-dependent logging failure |
| Tests | Wrote the measurement and rendering cases | Ran them on original code and checked Unicode expectations against Rich's expansion |
| Repair | Reused the existing expansion methods | Ran all tests, formatting, type checks, and the visible demo |
| Submission | Prepared the report and demonstration commands | Preserved a test-only commit for reproducing the original failures |

Codex initially suspected that `NO_COLOR` caused the logging snapshot failure. Removing that variable did not fix it. Inspecting the missing hyperlinks and rerunning the test through a path without spaces identified the relevant environment difference. This was an AI hypothesis that the experiment rejected, and it was recorded before the repair work.

The public issue supplied the reproduction and describes other contributors' investigations. The implementation was developed from the checked-out Rich methods and local tests, with no patches imported from another contributor's fork. The contribution guide and AI policy were read. Rich requires a maintainer-approved solution discussion and AI disclosure for an AI-generated upstream PR. The course allows grading the work in the student's fork. [Rich AI policy](https://github.com/Textualize/rich/blob/main/AI_POLICY.md)
