"""Regression tests for tab sizing in Rich issue #4255."""

from io import StringIO

import pytest

from rich.cells import cell_len
from rich.console import Console
from rich.measure import Measurement
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text


@pytest.mark.parametrize(
    "content, tab_size, console_tab_size, expected_width",
    [
        ("ab\tcd", None, 8, 10),
        ("ab\tcd", 4, 8, 6),
        ("ab\tcd", None, 4, 6),
        ("ab\tcd", 8, 4, 10),
        ("\t", None, 8, 8),
        ("a\tb\n ab\tcd", None, 8, 10),
        ("界\tz", None, 8, 9),
        ("e\u0301\tz", None, 8, 9),
        ("ab\tcd", 0, 4, 10),
    ],
    ids=[
        "default-eight",
        "explicit-four",
        "inherit-console-four",
        "text-overrides-console",
        "tab-only",
        "multiple-lines",
        "wide-character",
        "combining-character",
        "zero-uses-renderer-fallback",
    ],
)
def test_text_measurement_includes_tab_spaces(
    content, tab_size, console_tab_size, expected_width
):
    console = Console(width=80, tab_size=console_tab_size, _environ={})
    text = Text(content, tab_size=tab_size)

    measured = Measurement.get(console, console.options, text)

    assert measured.maximum == expected_width


def test_measuring_text_preserves_content_and_styles():
    console = Console(width=80, _environ={})
    text = Text("ab\tcd", style="bold", tab_size=4)
    text.stylize("red", 3, 5)
    original = text.copy()

    Measurement.get(console, console.options, text)

    assert text.plain == original.plain
    assert text.spans == original.spans
    assert text.style == original.style
    assert text.tab_size == original.tab_size


@pytest.mark.parametrize("tab_size", [None, 2, 8], ids=["default-four", "two", "eight"])
def test_syntax_measures_tabs_like_the_spaces_it_displays(tab_size):
    console = Console(width=80, _environ={})
    code = "def greet():\n\tprint('hello')"
    options = {} if tab_size is None else {"tab_size": tab_size}
    effective_tab_size = 4 if tab_size is None else tab_size
    tabbed = Syntax(code, "python", **options)
    expanded = Syntax(code.expandtabs(effective_tab_size), "python", **options)

    assert Measurement.get(console, console.options, tabbed) == Measurement.get(
        console, console.options, expanded
    )


@pytest.mark.parametrize(
    "options",
    [
        {"line_numbers": True},
        {"padding": (1, 3)},
        {"dedent": True},
        {"code_width": 12},
    ],
    ids=["line-numbers", "padding", "dedent", "explicit-code-width"],
)
def test_syntax_tab_measurement_respects_layout_options(options):
    console = Console(width=80, _environ={})
    code = "def greet():\n\tprint('hello')"
    tabbed = Syntax(code, "python", **options)
    expanded = Syntax(code.expandtabs(4), "python", **options)

    assert Measurement.get(console, console.options, tabbed) == Measurement.get(
        console, console.options, expanded
    )


def test_syntax_measurement_uses_displayed_indentation():
    console = Console(width=80, _environ={})
    tabbed = Syntax("\tpass", "python", dedent=True)
    unindented = Syntax("pass", "python")

    assert Measurement.get(console, console.options, tabbed) == Measurement.get(
        console, console.options, unindented
    )


def test_table_fits_a_tabbed_path_when_space_is_available():
    output = StringIO()
    console = Console(file=output, width=80, color_system=None, _environ={})
    table = Table("name", "value")
    table.add_row("path\t/usr/bin", "1")

    console.print(table)

    # After four letters, a tab advances four spaces to the next tab stop.
    assert any("path    /usr/bin" in line for line in output.getvalue().splitlines())


def test_fitted_panel_shows_the_complete_tab_indented_code_line():
    output = StringIO()
    console = Console(file=output, width=80, color_system=None, _environ={})
    code = 'func main() {\n\tfmt.Println("hello")\n}'

    console.print(Panel.fit(Syntax(code, "go")))

    assert '    fmt.Println("hello")' in output.getvalue()


@pytest.mark.parametrize("content", ["", "hello", "ab cd", "界", "e\u0301"])
def test_text_without_tabs_keeps_its_width(content):
    console = Console(width=80, _environ={})

    measured = Measurement.get(console, console.options, Text(content))

    assert measured.maximum == cell_len(content)


def test_explicit_panel_width_is_respected_with_tabs():
    output = StringIO()
    console = Console(file=output, width=80, color_system=None, _environ={})
    code = 'func main() {\n\tfmt.Println("hello")\n}'

    console.print(Panel(Syntax(code, "go"), width=12))

    lines = output.getvalue().splitlines()
    assert lines
    assert all(cell_len(line) == 12 for line in lines)
