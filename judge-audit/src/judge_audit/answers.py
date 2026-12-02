"""Final-answer extraction and equivalence.

Two families:

* GSM8K: the answer is whatever follows "The final answer is". The extraction regex and the
  string normalisation reproduce the lm-evaluation-harness task ``gsm8k-cot-llama``, which is
  what AutoJudge uses to decide whether two answers are the same during its label search
  (``lm_eval_utils.GSM8KParser`` / ``GSM8KExactMatcher`` in garipovroma/autojudge). That
  comparison is on strings: "18" and "18.00" are different. ``mode="numeric"`` compares values.
  That regex is case-sensitive: "Therefore, the final answer is $18." gives ``[invalid]``, in
  AutoJudge's labels as here (seen on real output of Qwen2.5-1.5B). ``mode="lenient"`` also
  accepts a lower-case "the", a colon and markdown bold, and compares values. It is NOT what the
  published labels were made with; use it knowingly, for a whole store or not at all.

* MATH: the answer is the content of the last ``\\boxed{...}``, normalised as in appendix D of
  Lewkowycz et al. (2022, "Minerva"), then compared as strings and, if they differ, as sympy
  expressions. This follows the ``minerva_math`` task of lm-evaluation-harness (MIT licence),
  itself derived from the MATH dataset code of Hendrycks et al. (MIT licence).

``Ans`` in the slides is ``AnswerSpec.extract``; "compared up to equivalence" is ``AnswerSpec.equiv``.
"""

from __future__ import annotations

import re
import signal
from dataclasses import dataclass
from typing import Callable, Optional

INVALID_GSM8K = "[invalid]"
INVALID_MATH = "[invalidanswer]"

# --------------------------------------------------------------------------------------
# GSM8K
# --------------------------------------------------------------------------------------

_GSM8K_REGEX = re.compile(r"The final answer is ((-?[$0-9.,]{2,})|(-?[0-9]+))")
_GSM8K_IGNORE = [",", r"\$", r"(?s).*#### ", r"\.$"]


def extract_gsm8k(text: str) -> str:
    """Last "The final answer is <number>" of ``text``, or ``[invalid]``."""
    matches = _GSM8K_REGEX.findall(text)
    if not matches:
        return INVALID_GSM8K
    groups = [g for g in matches[-1] if g]
    return groups[0].strip() if groups else INVALID_GSM8K


_GSM8K_REGEX_LENIENT = re.compile(r"[Tt]he final answer is:?\s*\**\s*((-?[$0-9.,]{2,})|(-?[0-9]+))")


def extract_gsm8k_lenient(text: str) -> str:
    """As ``extract_gsm8k``, also accepting "the final answer is", "is:" and "is **18**"."""
    matches = _GSM8K_REGEX_LENIENT.findall(text)
    if not matches:
        return INVALID_GSM8K
    groups = [g for g in matches[-1] if g]
    return groups[0].strip() if groups else INVALID_GSM8K


def normalize_gsm8k(answer: str) -> str:
    """lm-evaluation-harness normalisation: drop commas, dollars, a "#### " prefix, a final dot."""
    out = answer
    for pattern in _GSM8K_IGNORE:
        out = re.sub(pattern, "", out)
    return out.lower()


def gsm8k_gold(dataset_answer: str) -> str:
    """Reference answer of a GSM8K record (the text after '#### ')."""
    idx = dataset_answer.rfind("#### ")
    return dataset_answer[idx + 5 :].strip() if idx >= 0 else dataset_answer.strip()


def parse_number(answer: str) -> Optional[float]:
    """Numeric value of an extracted GSM8K answer, or None."""
    cleaned = re.sub(r"[^0-9.\-]", "", answer).rstrip(".")
    if cleaned in ("", "-", ".", "-."):
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def gsm8k_equiv_strict(a: str, b: str) -> bool:
    return normalize_gsm8k(a) == normalize_gsm8k(b)


def gsm8k_equiv_numeric(a: str, b: str) -> bool:
    """Equal as numbers when both parse; otherwise fall back to the string comparison."""
    x, y = parse_number(a), parse_number(b)
    if x is None or y is None:
        return gsm8k_equiv_strict(a, b)
    return abs(x - y) <= 1e-6 * max(1.0, abs(x), abs(y))


# --------------------------------------------------------------------------------------
# MATH
# --------------------------------------------------------------------------------------

_SUBSTITUTIONS = [
    ("an ", ""),
    ("a ", ""),
    (".$", "$"),
    ("\\$", ""),
    (r"\ ", ""),
    (" ", ""),
    ("mbox", "text"),
    (",\\text{and}", ","),
    ("\\text{and}", ","),
    ("\\text{m}", "\\text{}"),
]
_REMOVED_EXPRESSIONS = [
    "square", "ways", "integers", "dollars", "mph", "inches", "ft", "hours", "km", "units",
    "\\ldots", "sue", "points", "feet", "minutes", "digits", "cents", "degrees", "cm", "gm",
    "pounds", "meters", "meals", "edges", "students", "childrentickets", "multiples",
    "\\text{s}", "\\text{.}", "\\text{\ns}", "\\text{}^2", "\\text{}^3", "\\text{\n}",
    "\\text{}", r"\mathrm{th}", r"^\circ", r"^{\circ}", r"\;", r",\!", "{,}", '"', "\\dots",
]


def last_boxed_only_string(text: str) -> Optional[str]:
    """The last ``\\boxed{...}`` (or ``\\fbox{...}``) of ``text``, braces included."""
    idx = text.rfind("\\boxed")
    if "\\boxed " in text:
        return "\\boxed " + text.split("\\boxed ")[-1].split("$")[0]
    if idx < 0:
        idx = text.rfind("\\fbox")
        if idx < 0:
            return None
    depth = 0
    for i in range(idx, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[idx : i + 1]
    return None


def remove_boxed(boxed: str) -> Optional[str]:
    if boxed.startswith("\\boxed "):
        return boxed[len("\\boxed ") :]
    for left in ("\\boxed{", "\\fbox{"):
        if boxed.startswith(left) and boxed.endswith("}"):
            return boxed[len(left) : -1]
    return None


def normalize_final_answer(final_answer: str) -> str:
    """Normalisation of appendix D of Lewkowycz et al. (2022)."""
    final_answer = final_answer.split("=")[-1]
    for before, after in _SUBSTITUTIONS:
        final_answer = final_answer.replace(before, after)
    for expr in _REMOVED_EXPRESSIONS:
        final_answer = final_answer.replace(expr, "")

    # answer inside LaTeX maths, bold, a box, ...
    final_answer = re.sub(r"(.*?)(\$)(.*?)(\$)(.*)", "$\\3$", final_answer)
    final_answer = re.sub(r"(\\text\{)(.*?)(\})", "\\2", final_answer)
    final_answer = re.sub(r"(\\textbf\{)(.*?)(\})", "\\2", final_answer)
    final_answer = re.sub(r"(\\overline\{)(.*?)(\})", "\\2", final_answer)
    final_answer = re.sub(r"(\\boxed\{)(.*)(\})", "\\2", final_answer)

    # shorthand TeX: \fracab -> \frac{a}{b}, \sqrta -> \sqrt{a}
    final_answer = re.sub(r"(frac)([^{])(.)", "frac{\\2}{\\3}", final_answer)
    final_answer = re.sub(r"(sqrt)([^{])", "sqrt{\\2}", final_answer)
    final_answer = final_answer.replace("$", "")

    # 100,000 -> 100000
    if final_answer.replace(",", "").isdigit():
        final_answer = final_answer.replace(",", "")
    return final_answer


def extract_math(text: str) -> str:
    """Normalised content of the last box of ``text``, or ``[invalidanswer]``."""
    boxed = last_boxed_only_string(text)
    if not boxed:
        return INVALID_MATH
    inner = remove_boxed(boxed)
    if inner is None:
        return INVALID_MATH
    return normalize_final_answer(inner)


class _Timeout:
    """Wall-clock limit for sympy, which can hang on odd inputs. Main thread and Unix only."""

    def __init__(self, seconds: int):
        self.seconds = seconds
        self.active = False

    def _handle(self, signum, frame):  # pragma: no cover - timing dependent
        raise TimeoutError()

    def __enter__(self):
        try:
            self._old = signal.signal(signal.SIGALRM, self._handle)
            signal.alarm(self.seconds)
            self.active = True
        except (ValueError, AttributeError):  # not in the main thread, or no SIGALRM
            self.active = False
        return self

    def __exit__(self, *exc):
        if self.active:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, self._old)
        return False


_SYMPY_STATE = {"checked": False, "ok": False, "error": ""}


def sympy_latex_available() -> bool:
    """True when sympy can parse LaTeX here (needs antlr4-python3-runtime==4.11)."""
    if not _SYMPY_STATE["checked"]:
        _SYMPY_STATE["checked"] = True
        try:
            from sympy.parsing.latex import parse_latex

            parse_latex("\\frac{1}{2}")
            _SYMPY_STATE["ok"] = True
        except Exception as exc:  # ImportError, or antlr version mismatch
            _SYMPY_STATE["error"] = f"{type(exc).__name__}: {exc}"
    return _SYMPY_STATE["ok"]


def sympy_equiv(a: str, b: str, seconds: int = 5) -> bool:
    """True when two normalised LaTeX strings parse to expressions whose difference simplifies to 0."""
    if not sympy_latex_available():
        return False
    import sympy
    from sympy.parsing.latex import parse_latex

    try:
        with _Timeout(seconds):
            x, y = parse_latex(a), parse_latex(b)
            return bool(sympy.simplify(x - y) == 0)
    except Exception:
        return False


def math_equiv(a: str, b: str, use_sympy: bool = True) -> bool:
    """Equivalence of two answers already extracted with :func:`extract_math`."""
    if a.strip() == b.strip():
        return True
    if INVALID_MATH in (a, b):
        return False
    return use_sympy and sympy_equiv(a, b)


# --------------------------------------------------------------------------------------
# Common interface
# --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class AnswerSpec:
    """How a task reads the final answer of a response and compares two answers."""

    name: str
    extract: Callable[[str], str]
    equiv: Callable[[str, str], bool]
    invalid: str

    def valid(self, answer: str) -> bool:
        return answer != self.invalid

    def same(self, text_a: str, text_b: str) -> bool:
        return self.equiv(self.extract(text_a), self.extract(text_b))


def answer_spec(kind: str, mode: Optional[str] = None) -> AnswerSpec:
    """``kind`` is 'gsm8k' or 'math'. ``mode``: gsm8k -> 'lm_eval' (default), 'numeric' or 'lenient';
    math -> 'sympy' (default) or 'string'."""
    if kind == "gsm8k":
        mode = mode or "lm_eval"
        if mode == "lm_eval":
            return AnswerSpec("gsm8k/lm_eval", extract_gsm8k, gsm8k_equiv_strict, INVALID_GSM8K)
        if mode == "numeric":
            return AnswerSpec("gsm8k/numeric", extract_gsm8k, gsm8k_equiv_numeric, INVALID_GSM8K)
        if mode == "lenient":
            return AnswerSpec("gsm8k/lenient", extract_gsm8k_lenient, gsm8k_equiv_numeric, INVALID_GSM8K)
        raise ValueError(f"unknown gsm8k answer mode {mode!r}")
    if kind == "math":
        mode = mode or "sympy"
        if mode == "sympy":
            return AnswerSpec("math/sympy", extract_math, lambda a, b: math_equiv(a, b, True), INVALID_MATH)
        if mode == "string":
            return AnswerSpec("math/string", extract_math, lambda a, b: math_equiv(a, b, False), INVALID_MATH)
        raise ValueError(f"unknown math answer mode {mode!r}")
    raise ValueError(f"unknown answer kind {kind!r}")
