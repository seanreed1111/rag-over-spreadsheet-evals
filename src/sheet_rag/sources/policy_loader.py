"""Load policy documents as sentence chunks with line ranges (architecture §8.5).

Each `POL-00N.md` is one document whose id is its file stem. Line 1 is the `# title`, and the
passage starts after the first blank line. The passage is split into sentences; each keeps the
lines it covers (Decision 20) and its exact text, so a citation quotes one sentence, never the
passage.
"""

import re
from bisect import bisect_right
from pathlib import Path
from typing import Final

from sheet_rag.contracts.models import Citation, PolicyChunk, PolicyLocation
from sheet_rag.sources.errors import SourceError

# A sentence ends at `.`, `!` or `?` followed by white space, or at the end of the passage.
SENTENCE: Final = re.compile(r"\S.*?(?:[.!?](?=\s|$)|$)", re.DOTALL)


def load_policies(project_root: Path, policy_dir: str) -> list[PolicyChunk]:
    """Every sentence chunk of every `*.md` document in the folder, in file name order."""
    folder = project_root / policy_dir
    paths = sorted(folder.glob("*.md"))
    if not paths:
        msg = f"{policy_dir}: no policy documents"
        raise SourceError(msg)
    return [chunk for path in paths for chunk in read_policy(path, project_root)]


def read_policy(path: Path, project_root: Path) -> list[PolicyChunk]:
    """One document's sentence chunks; the citation file is relative to the project root."""
    label = path.relative_to(project_root).as_posix()
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        msg = f"{label}: cannot read: {error}"
        raise SourceError(msg) from error
    if not lines or not lines[0].startswith("# "):
        msg = f"{label}: line 1 must be a '# title'"
        raise SourceError(msg)
    if "" not in lines[1:]:
        msg = f"{label}: no blank line after the title, so no passage"
        raise SourceError(msg)
    first = lines.index("", 1) + 1  # 0-based index of the passage's first line
    return _chunks(path.stem, label, lines[first:], first_line=first + 1)


def _chunks(document_id: str, label: str, lines: list[str], first_line: int) -> list[PolicyChunk]:
    """Split the passage into sentences, mapping each back to the lines it covers."""
    joined = " ".join(lines)
    starts = [0]
    for line in lines[:-1]:
        starts.append(starts[-1] + len(line) + 1)
    matches = list(SENTENCE.finditer(joined))
    spans = [
        (
            first_line + bisect_right(starts, match.start()) - 1,
            first_line + bisect_right(starts, match.end() - 1) - 1,
        )
        for match in matches
    ]
    chunks: list[PolicyChunk] = []
    for number, (match, block) in enumerate(zip(matches, _blocks(spans), strict=True), start=1):
        location = PolicyLocation(file=label, line_start=block[0], line_end=block[1])
        quote = " ".join(match.group().split())
        citation = Citation(source_id=document_id, location=location, quote=quote)
        chunks.append(PolicyChunk(chunk_id=f"{document_id}#s{number}", citation=citation))
    if not chunks:
        msg = f"{label}: the passage is empty"
        raise SourceError(msg)
    return chunks


def _blocks(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Each sentence's cited lines: the block of lines that sentences crossing a break join.

    A sentence that runs across a line break joins those lines into one block, and every sentence
    in the block cites the whole block (Decision 20): POL-003's first sentence lies on line 3 but
    shares it with a sentence that runs on to line 4, so both cite lines 3-4.
    """
    merged: list[list[int]] = []
    for start, end in spans:  # in passage order, so starts never decrease
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [next((s, e) for s, e in merged if s <= start <= e) for start, _ in spans]
