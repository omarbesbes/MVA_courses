# Which signal knows that a mismatch is harmful? Store `release-llama-gsm8k-0shot`

145729 labelled mismatches from 7470 problems, 18.9% important.
Risk orientation: the one assumed by the method that uses the signal; AUROC below 0.5 means the opposite orientation works better.

| signal | AUROC | 95% CI | accepted harmless at 90% recall | AUPRC | n |
|---|---|---|---|---|---|
| aj-llama-gsm8k-0shot judge, trained here, held-out problems | 0.791 | 0.786 to 0.796 | 46.2% | 0.486 | 145729 |
| judi-autojudge judge, trained elsewhere, applied as is | 0.786 | 0.781 to 0.791 | 45.7% | 0.463 | 145729 |
| selfjudge-auto judge, trained elsewhere, applied as is | 0.689 | 0.682 to 0.696 | 27.4% | 0.339 | 145729 |
| free signals combined by a logistic regression, held-out | 0.683 | 0.677 to 0.689 | 24.9% | 0.341 | 145729 |
| KL(target || draft)  [JuDi] | 0.641 | 0.636 to 0.646 | 21.3% | 0.303 | 145729 |
| Jensen-Shannon divergence | 0.637 | 0.632 to 0.642 | 20.9% | 0.300 | 145729 |
| selfjudge judge, trained elsewhere, applied as is | 0.635 | 0.629 to 0.642 | 21.5% | 0.287 | 145729 |
| KL(draft || target) | 0.629 | 0.623 to 0.634 | 20.5% | 0.296 | 145729 |
| total variation distance | 0.626 | 0.622 to 0.631 | 18.8% | 0.294 | 145729 |
| draft probability of the target token (low = risky) | 0.618 | 0.613 to 0.622 | 17.4% | 0.284 | 145729 |
| target probability of the draft token (low = risky)  [top-k] | 0.614 | 0.610 to 0.619 | 18.6% | 0.280 | 145729 |
| log-probability margin, target vs draft token | 0.583 | 0.579 to 0.589 | 13.4% | 0.269 | 145729 |
| logit margin, target vs draft token | 0.583 | 0.579 to 0.589 | 13.4% | 0.269 | 145729 |
| rank of the draft token for the target  [top-k] | 0.570 | 0.567 to 0.574 | 3.0% | 0.252 | 145729 |
| target entropy, top 3  [FLy, code] | 0.519 | 0.516 to 0.524 | 12.5% | 0.230 | 145729 |
| draft confidence in its token | 0.512 | 0.506 to 0.518 | 6.5% | 0.239 | 145729 |
| random score (orientation reversed) | 0.500 | 0.496 to 0.503 | 9.7% | 0.190 | 145729 |
| target confidence, max p  [JuDi gate] (orientation reversed) | 0.491 | 0.487 to 0.497 | 5.2% | 0.225 | 145729 |
| draft entropy (low = risky) (orientation reversed) | 0.472 | 0.467 to 0.479 | 4.9% | 0.222 | 145729 |
| target entropy, normalised  [FLy, paper] (orientation reversed) | 0.446 | 0.441 to 0.452 | 3.7% | 0.208 | 145729 |
| target entropy (low = risky) (orientation reversed) | 0.446 | 0.441 to 0.452 | 3.7% | 0.208 | 145729 |
