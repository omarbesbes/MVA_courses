"""judge-audit: answer-level audit of judges in lossy speculative decoding.

Modules
-------
io_utils    atomic writes, resumable JSONL shards
answers     final-answer extraction and equivalence (GSM8K, MATH)
tasks       datasets and prompts
lm          cached language-model wrapper (Hugging Face) and pair loading
toy         deterministic toy models for tests
signals     per-position signals computed from target and draft distributions
rules       acceptance rules (exact, top-k, entropy gate, FLy, JuDi, classifier, oracle labels)
decoding    greedy generation and the common speculative decoding loop
search      AutoJudge label search (swap one token, let the target finish, compare answers)
store       on-disk format for labelled mismatches
release     reader for AutoJudge's published search output
classifier  logistic-regression judge, cross-validated scores, safe loading of third-party heads
ranking     which signal separates harmful from harmless mismatches (AUROC and friends)
metrics     flips, cost per answer, length inflation, bootstrap
plots       figures
cli         command line entry points (python -m judge_audit ...)
"""

__version__ = "0.1.0"
