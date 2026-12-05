# Step 1a on the DCE cluster (CPU only), 4-5 Dec 2026

Results of step 1a of `course` for `llama-gsm8k-0shot`, run on the CentraleSupélec DCE cluster
(Metz) because the Ruche account had expired. No DCE GPU holds the float32 Llama pair (16 GB at most),
so everything ran on CPU nodes (32 cores, 56 GB), including the check of hidden states.

- Code: commit `33bfaaa` (Python unchanged). The Slurm scripts were adapted for the DCE (no
  `--gres`, DCE partitions, a CPU-only chain `published`); those changes are not in this commit.
- Environment: Python 3.11.5, torch 2.7.1+cpu, transformers 4.53.1, scikit-learn 1.6.1.
- `ja-test`: 64 passed; `ja-selftest`: passed.

| Job | Output |
|---|---|
| `release-llama-gsm8k-0shot` | `store-release-llama-gsm8k-0shot.json` |
| `head-aj-llama-gsm8k-0shot` | `head-aj-llama-gsm8k-0shot.json` |
| `rank-release-llama-gsm8k-0shot` | `rank-*.md`, `.json`, `.png`, `.pdf`; `roc-*.png`, `.pdf` |
| `verify-llama-gsm8k-0shot` (float32, 20 problems, CPU) | `verify-release-llama-gsm8k-0shot-float32.json` |

## What they say

1. **Store**: 7,473 problems, 145,729 labelled mismatches, 18.9% important. Our 0-shot Llama prompt is
   token-identical to the released sequences for all 7,473 problems. Unlike the Qwen file, the
   field `id` of the Llama file *is* the problem index (`prompt_match_by_id` = 7,473,
   `prompt_match_by_position` = 0). `signal_check`: argmax through the output heads gives the stored
   target token for 96.0% of mismatches and the draft token for 96.5% (median gap 0.05 logit).
2. **Judge** (DD-DT, C = 1e-4): AUROC 0.791 out of fold (95% interval 0.786 to 0.796). The AutoJudge
   head shipped in the JuDi repository, applied as is: 0.786.
3. **Ranking**: best free signal KL(target ‖ draft) 0.641; all free signals combined 0.683; target
   entropy (FLy) 0.446 to 0.519. At 90% recall the judge accepts 46.2% of harmless mismatches, KL 21.3%.
4. **Hidden states**: our float32 states differ from the released ones by a median relative error of
   1.3e-2 (cosine 0.9999): by HANDOFF.md, step 2.6.5, the release was probably computed in bfloat16
   (not yet confirmed with a bfloat16 run). The judge's probability moves by a median of 0.0008
   between their features and ours, so a judge trained on the release can read our hidden states.
