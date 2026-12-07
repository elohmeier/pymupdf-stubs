from collections.abc import Iterator
from typing import Any

from . import Page, TextPage

class CellGroup:
    cells: list[tuple[float, float, float, float] | None]
    bbox: tuple[float, float, float, float]
    def __init__(
        self, cells: list[tuple[float, float, float, float] | None]
    ) -> None: ...

class TableRow(CellGroup): ...

class TableHeader:
    bbox: tuple[float, float, float, float]
    cells: list[tuple[float, float, float, float]]
    names: list[str]
    external: bool
    def __init__(
        self,
        bbox: tuple[float, float, float, float],
        cells: list[tuple[float, float, float, float]],
        names: list[str],
        above: bool,
    ) -> None: ...

class SpanCell:
    bbox: tuple[float, float, float, float] | None
    text: str
    colspan: int
    rowspan: int
    tag: str
    def __init__(
        self,
        bbox: tuple[float, float, float, float] | None,
        text: str,
        colspan: int,
        rowspan: int,
        tag: str = "td",
    ) -> None: ...

class Table:
    page: Page
    textpage: TextPage | None
    @property
    def bbox(self) -> tuple[float, float, float, float]: ...
    def extract(self, **kwargs: Any) -> list[list[str | None]]: ...
    @property
    def rows(self) -> list[TableRow]: ...
    @property
    def row_count(self) -> int: ...
    @property
    def col_count(self) -> int: ...
    @property
    def header(self) -> TableHeader: ...
    @header.setter
    def header(self, value: TableHeader) -> None: ...
    cells: list[tuple[float, float, float, float]]
    placements: list[list[SpanCell]] | None
    header_rows: int
    section_rows: tuple[int, ...]
    def to_html(self) -> str: ...
    def to_markdown(self, clean: bool = False, fill_empty: bool = True) -> str: ...
    def to_pandas(self, **kwargs: Any) -> Any: ...

class TableFinder:
    tables: list[Table]
    def __getitem__(self, i: int) -> Table: ...
    def __iter__(self) -> Iterator[Table]: ...
