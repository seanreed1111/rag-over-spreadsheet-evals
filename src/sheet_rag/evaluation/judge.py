"""The LLM judge (architecture §15.8): explanation quality only.

The judge reads the question, the answer's explanation and the passages it cites, and says
whether the explanation is clear, answers the question and claims nothing beyond the passages.
It never grades numbers, statuses or citations: code checks those, and the judge's verdict is
recorded apart from the stages, so it cannot change a stage score.

Only `answered` and `absent` answers are judged. Their explanation is the model's, written from
cited evidence; the explanation of an `unanswered` or `failed` answer is code's own message.
The cited quotes go in escaped `<document>` blocks under the explainer's preamble, so an
instruction inside a policy sentence is shown to the judge as data. A malformed reply or a failed
call is recorded as an error, never as a pass. A value the answer states is shown to the judge as
computed and checked by code (Step 81): a total is the sum of the cited rows, so it appears in
none of them, and without that line the judge failed KA-1's correct total. The judge is not
trusted until its verdicts are calibrated against human labels (Step 82).
"""

from collections.abc import Sequence
from typing import Final, Protocol

from pydantic import ValidationError

from sheet_rag.contracts.models import Answer, Citation, JudgeResult, JudgeVerdict, Status
from sheet_rag.model.base import ModelError, ModelOutput
from sheet_rag.model.prompts import DOCUMENT_PREAMBLE, ChatMessage, escape

JUDGED_STATUSES: Final = frozenset({Status.ANSWERED, Status.ABSENT})

JUDGE_SYSTEM: Final = f"""You grade the explanation in an answer about counterparty credit \
exposure or credit policy. Grade the explanation's quality only: code has already checked the \
numbers, the status and the citations, so do not grade them.

Reply "pass" only when all three hold:
1. The explanation is clear and short enough to read at once.
2. It answers the question that was asked.
3. It claims nothing beyond the cited passages and the value computed by code.
A value computed by code is correct, even when it appears in no single passage (a total adds \
several rows). Otherwise reply "fail". Give the reason in one sentence. Reply with one JSON \
object and nothing else.
- {DOCUMENT_PREAMBLE}"""

JUDGE_FORMAT: Final[dict[str, object]] = {
    "type": "json_schema",
    "json_schema": {"name": "verdict", "schema": JudgeVerdict.model_json_schema(), "strict": True},
}


class JudgeChat(Protocol):
    """Anything that sends chat messages with a reply format, as `MistralClient.chat` does."""

    async def chat(
        self, messages: Sequence[ChatMessage], reply_format: dict[str, object]
    ) -> ModelOutput:
        """The model's reply, unvalidated."""
        ...


def judge_messages(question: str, answer: Answer) -> list[ChatMessage]:
    """The rubric, then the question, any value code computed, the explanation and the passages."""
    lines = [f"Question: {question}", f"Answer status: {answer.status}"]
    if answer.value is not None:
        unit = "" if answer.unit is None else f" {answer.unit}"
        lines.append(f"Value computed and checked by code: {answer.value}{unit}")
    lines += [
        f"<explanation>\n{escape(answer.explanation)}\n</explanation>",
        "Cited passages:",
        *(_passage(citation) for citation in answer.citations),
    ]
    return [
        ChatMessage(role="system", content=JUDGE_SYSTEM),
        ChatMessage(role="user", content="\n".join(lines)),
    ]


async def judge_answer(chat: JudgeChat, question: str, answer: Answer) -> JudgeResult | None:
    """The judge's verdict on the answer, an error result, or None when it is not judged."""
    if answer.status not in JUDGED_STATUSES:
        return None
    try:
        output = await chat.chat(judge_messages(question, answer), JUDGE_FORMAT)
    except ModelError as error:  # a timeout is a ModelError too
        return JudgeResult(error=f"judge call failed: {error}")
    try:
        verdict = JudgeVerdict.model_validate_json(output.text)
    except ValidationError as error:
        problems = error.error_count()
        return JudgeResult(error=f"malformed verdict ({problems} problems)", model=output.model)
    return JudgeResult(verdict=verdict, model=output.model)


def _passage(citation: Citation) -> str:
    source = escape(citation.source_id)
    location = escape(citation.location_label)
    return (
        f'<document source_id="{source}" location="{location}">\n'
        f"{escape(citation.quote)}\n</document>"
    )
