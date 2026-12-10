"""Show the tab measurement cases from Rich issue #4255."""

from rich.console import Console
from rich.measure import Measurement
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text


def main() -> None:
    console = Console(width=80, color_system=None, _environ={})
    console.print("Tab width measurement")
    for tab_size in (8, 4):
        text = Text("ab\tcd", tab_size=tab_size)
        measured = Measurement.get(console, console.options, text).maximum
        displayed = text.copy()
        displayed.expand_tabs()
        console.print(
            f"Tab size {tab_size}: measured {measured}, displayed {displayed.cell_len}"
        )

    table = Table("name", "value")
    table.add_row("path\t/usr/bin", "1")
    console.print(table)

    code = 'func main() {\n\tfmt.Println("hello")\n}'
    console.print(Panel.fit(Syntax(code, "go")))


if __name__ == "__main__":
    main()
