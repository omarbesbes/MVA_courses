# Preliminary result, computed before any cluster run

Source: AutoJudge's published search output for Qwen2.5-0.5B → Qwen2.5-7B on GSM8K (8-shot),
first 1,500 training problems of the file, 33,839 labelled mismatches. Computed on CPU with

    python -m judge_audit convert-release --key qwen-gsm8k-8shot --limit 1500
    python -m judge_audit train-head --store release-qwen-gsm8k-8shot --name aj-qwen-rp-1500 --c-grid 1e-6,1e-5,1e-4,1e-3,1e-2,1e-1
    python -m judge_audit rank --store release-qwen-gsm8k-8shot --oof aj-qwen-rp-1500

Limits: one fifth of the file; the target is the one of the published labels (repetition penalty
1.05, see HANDOFF.md section 4); signals are recomputed from the stored hidden states. The run on
the full files on the cluster replaces these files (they then appear under `results/ruche/`).
