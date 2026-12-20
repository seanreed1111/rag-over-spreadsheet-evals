"""The header rule shared by the CSV and XLSX loaders, so the two cannot drift."""

from sheet_rag.sources.errors import SourceError


def check_header(header: list[str], columns: tuple[str, ...], where: str) -> None:
    """The header must hold exactly the declared columns, each once, in any order.

    `where` names the header in the error, e.g. `data/exposures.csv:1`.
    """
    duplicates = sorted({name for name in header if header.count(name) > 1})
    missing = sorted(set(columns) - set(header))
    extra = sorted(set(header) - set(columns))
    if duplicates or missing or extra:
        msg = (
            f"{where}: header does not match the declared columns: "
            f"missing {missing}, extra {extra}, duplicated {duplicates}"
        )
        raise SourceError(msg)
