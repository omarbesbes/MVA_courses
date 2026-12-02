"""Tasks: problems, prompts, answers.

Prompts
-------
The GSM8K prompts for the Llama pair reproduce AutoJudge's character for character
(``prompts.py`` and ``src/find_important_tokens.py`` in garipovroma/autojudge, Apache-2.0; the
few-shot examples come from lm-evaluation-harness ``gsm8k-cot-llama``). This matters: the labels
and hidden states AutoJudge published were computed with these prompts, so a classifier trained
on them only applies to text decoded from the same prompts. Two details are unusual and kept:

* a fixed system block with the dates "December 2023" and "26 Jul 2024";
* the assistant header is NOT followed by a blank line; the model writes it as its first token.

For Qwen, AutoJudge uses the tokenizer's chat template with the same user text, and the eight
examples as previous turns.

The MATH prompt is the one of Meta's Llama 3.1 evaluations, as used in AutoJudge's
``eval/run_math500.py``. AutoJudge tokenises it without a begin-of-text token and without a
system block (style ``"autojudge"``); the default here (style ``"chat"``) adds both, with the
same fixed system block as for GSM8K. No labels are published for MATH, so nothing depends on
reproducing that detail.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from .answers import AnswerSpec, answer_spec, gsm8k_gold, math_equiv, normalize_final_answer
from .io_utils import read_jsonl
from .lm import ModelPair

# --------------------------------------------------------------------------------------
# Prompt pieces
# --------------------------------------------------------------------------------------

LLAMA_SYSTEM = (
    "<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n"
    "Cutting Knowledge Date: December 2023\nToday Date: 26 Jul 2024\n\n<|eot_id|>"
)
LLAMA_USER = "<|start_header_id|>user<|end_header_id|>\n\n"
LLAMA_ASSISTANT = "<|eot_id|><|start_header_id|>assistant<|end_header_id|>"

GSM8K_INSTRUCTION = "Given the following problem, reason and give a final answer to the problem.\nProblem: "
GSM8K_FORMAT = (
    'Your response should end with "The final answer is [answer]" where [answer] is the response to the problem.'
)
GSM8K_SHOTS = [
    (
        "There are 15 trees in the grove. Grove workers will plant trees in the grove today. After they are done, "
        "there will be 21 trees. How many trees did the grove workers plant today?",
        "There are 15 trees originally. Then there were 21 trees after some more were planted. So there must have "
        "been 21 - 15 = 6. The final answer is 6",
    ),
    (
        "If there are 3 cars in the parking lot and 2 more cars arrive, how many cars are in the parking lot?",
        "There are originally 3 cars. 2 more cars arrive. 3 + 2 = 5. The final answer is 5",
    ),
    (
        "Leah had 32 chocolates and her sister had 42. If they ate 35, how many pieces do they have left in total?",
        "Originally, Leah had 32 chocolates. Her sister had 42. So in total they had 32 + 42 = 74. After eating 35, "
        "they had 74 - 35 = 39. The final answer is 39",
    ),
    (
        "Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did "
        "Jason give to Denny?",
        "Jason started with 20 lollipops. Then he had 12 after giving some to Denny. So he gave Denny 20 - 12 = 8. "
        "The final answer is 8",
    ),
    (
        "Shawn has five toys. For Christmas, he got two toys each from his mom and dad. How many toys does he have "
        "now?",
        "Shawn started with 5 toys. If he got 2 toys each from his mom and dad, then that is 4 more toys. 5 + 4 = 9. "
        "The final answer is 9",
    ),
    (
        "There were nine computers in the server room. Five more computers were installed each day, from monday to "
        "thursday. How many computers are now in the server room?",
        "There were originally 9 computers. For each of 4 days, 5 more computers were added. So 5 * 4 = 20 computers "
        "were added. 9 + 20 is 29. The final answer is 29",
    ),
    (
        "Michael had 58 golf balls. On tuesday, he lost 23 golf balls. On wednesday, he lost 2 more. How many golf "
        "balls did he have at the end of wednesday?",
        "Michael started with 58 golf balls. After losing 23 on tuesday, he had 58 - 23 = 35. After losing 2 more, "
        "he had 35 - 2 = 33 golf balls. The final answer is 33",
    ),
    (
        "Olivia has $23. She bought five bagels for $3 each. How much money does she have left?",
        "Olivia had 23 dollars. 5 bagels for 3 dollars each will be 5 x 3 = 15 dollars. So she has 23 - 15 dollars "
        "left. 23 - 15 is 8. The final answer is 8",
    ),
]

MATH_INSTRUCTION = (
    "Solve the following math problem efficiently and clearly:\n\n"
    "- For simple problems (2 steps or fewer):\nProvide a concise solution with minimal explanation.\n\n"
    "- For complex problems (3 steps or more):\nUse this step-by-step format:\n\n"
    "## Step 1: [Concise description]\n[Brief explanation and calculations]\n\n"
    "## Step 2: [Concise description]\n[Brief explanation and calculations]\n\n...\n\n"
    "Regardless of the approach, always conclude with:\n\n"
    "Therefore, the final answer is: $\\boxed{answer}$. I hope it is correct.\n\n"
    "Where [answer] is just the final number or expression that solves the problem.\n\nProblem: "
)


def gsm8k_user_text(question: str) -> str:
    return GSM8K_INSTRUCTION + question + "\n" + GSM8K_FORMAT


def llama_gsm8k_prompt(question: str, shots: int) -> str:
    """AutoJudge's GSM8K prompt for Llama 3.x, as one string that already holds the special tokens."""
    if shots not in (0, 8):
        raise ValueError("shots must be 0 or 8")
    text = LLAMA_SYSTEM
    if shots == 8:
        for q, a in GSM8K_SHOTS:
            text += LLAMA_USER + gsm8k_user_text(q) + LLAMA_ASSISTANT + "\n\n" + a + "<|eot_id|>"
    return text + LLAMA_USER + gsm8k_user_text(question) + LLAMA_ASSISTANT


def llama_math_prompt(problem: str, style: str = "chat") -> str:
    if style == "autojudge":
        return LLAMA_USER + MATH_INSTRUCTION + problem + LLAMA_ASSISTANT + "\n\n"
    if style == "chat":
        return LLAMA_SYSTEM + LLAMA_USER + MATH_INSTRUCTION + problem + LLAMA_ASSISTANT + "\n\n"
    raise ValueError(f"unknown prompt style {style!r}")


def gsm8k_chat_messages(question: str, shots: int) -> List[Dict[str, str]]:
    messages: List[Dict[str, str]] = []
    if shots == 8:
        for q, a in GSM8K_SHOTS:
            messages.append({"role": "user", "content": gsm8k_user_text(q)})
            messages.append({"role": "assistant", "content": a})
    elif shots != 0:
        raise ValueError("shots must be 0 or 8")
    messages.append({"role": "user", "content": gsm8k_user_text(question)})
    return messages


# --------------------------------------------------------------------------------------
# Problems and tasks
# --------------------------------------------------------------------------------------


@dataclass
class Problem:
    id: int
    question: str
    gold: str
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Task:
    name: str  # 'gsm8k' | 'math500' | ...
    kind: str  # 'gsm8k' | 'math'  (answer format)
    shots: int = 0
    answer_mode: Optional[str] = None
    max_new_tokens: int = 2048
    prompt_style: str = "chat"

    def spec(self, mode: Optional[str] = None) -> AnswerSpec:
        return answer_spec(self.kind, mode or self.answer_mode)

    # -- prompts -----------------------------------------------------------------------
    def prompt_text(self, pair: ModelPair, problem: Problem) -> Optional[str]:
        """The prompt as a string with special tokens, when the family has one (Llama)."""
        if pair.family == "llama3":
            if self.kind == "gsm8k":
                return llama_gsm8k_prompt(problem.question, self.shots)
            if self.kind == "math":
                return llama_math_prompt(problem.question, self.prompt_style)
        return None

    def prompt_ids(self, pair: ModelPair, problem: Problem) -> List[int]:
        text = self.prompt_text(pair, problem)
        tok = pair.tokenizer
        if text is not None:
            return [int(t) for t in tok(text, add_special_tokens=False)["input_ids"]]
        if self.kind == "gsm8k":
            messages = gsm8k_chat_messages(problem.question, self.shots)
        elif self.kind == "math":
            messages = [{"role": "user", "content": MATH_INSTRUCTION + problem.question}]
        else:
            raise ValueError(f"no prompt for task kind {self.kind!r}")
        ids = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=True)
        return [int(t) for t in ids]

    # -- answers -----------------------------------------------------------------------
    def correct(self, extracted: str, problem: Problem) -> bool:
        """Is an extracted answer the reference answer of the dataset?"""
        if self.kind == "gsm8k":
            return self.spec().equiv(extracted, problem.gold)
        if self.kind == "math":
            gold = problem.gold
            return math_equiv(extracted, gold) or math_equiv(extracted, normalize_final_answer(gold))
        raise ValueError(self.kind)


TASK_KINDS = {"gsm8k": "gsm8k", "math500": "math", "math": "math"}


def make_task(name: str, **options: Any) -> Task:
    if name not in TASK_KINDS:
        raise ValueError(f"unknown task {name!r}; known: {sorted(TASK_KINDS)}")
    return Task(name=name, kind=TASK_KINDS[name], **options)


def data_file(data_dir: Path | str, task: str, split: str) -> Path:
    return Path(data_dir) / f"{task}_{split}.jsonl"


def load_problems(data_dir: Path | str, task: str, split: str, limit: Optional[int] = None) -> List[Problem]:
    """Problems prepared by ``python -m judge_audit download`` (one JSON object per line)."""
    path = data_file(data_dir, task, split)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run `python -m judge_audit download --what data` on a machine with internet access."
        )
    rows = read_jsonl(path)
    problems = [Problem(id=int(r["id"]), question=r["question"], gold=r["gold"], meta=r.get("meta", {})) for r in rows]
    return problems[:limit] if limit else problems


def normalise_gsm8k_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """GSM8K records in file order; ``id`` is the line index, which is what AutoJudge stores."""
    return [
        {"id": i, "question": r["question"], "gold": gsm8k_gold(r["answer"]), "meta": {"solution": r["answer"]}}
        for i, r in enumerate(rows)
    ]


def normalise_math_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for i, r in enumerate(rows):
        meta = {k: r[k] for k in ("subject", "level", "unique_id", "type") if k in r}
        meta["solution"] = r.get("solution", "")
        out.append({"id": i, "question": r["problem"], "gold": str(r["answer"]), "meta": meta})
    return out
