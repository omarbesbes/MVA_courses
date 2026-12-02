# Which signal knows that a mismatch is harmful? Store `release-qwen-gsm8k-8shot`

33839 labelled mismatches from 1496 problems, 16.3% important.
Risk orientation: the one assumed by the method that uses the signal; AUROC below 0.5 means the opposite orientation works better.

| signal | AUROC | 95% CI | accepted harmless at 90% recall | AUPRC | n |
|---|---|---|---|---|---|
| aj-qwen-rp-1500 judge, trained here, held-out problems | 0.792 | 0.780 to 0.804 | 44.5% | 0.464 | 33839 |
| free signals combined by a logistic regression, held-out | 0.648 | 0.633 to 0.661 | 21.0% | 0.271 | 33839 |
| KL(target || draft)  [JuDi] | 0.621 | 0.607 to 0.633 | 19.8% | 0.241 | 33839 |
| Jensen-Shannon divergence | 0.617 | 0.603 to 0.629 | 19.5% | 0.242 | 33839 |
| total variation distance | 0.610 | 0.597 to 0.622 | 19.1% | 0.241 | 33839 |
| KL(draft || target) | 0.602 | 0.588 to 0.613 | 18.3% | 0.246 | 33839 |
| draft probability of the target token (low = risky) | 0.597 | 0.586 to 0.607 | 15.9% | 0.227 | 33839 |
| target probability of the draft token (low = risky)  [top-k] | 0.592 | 0.580 to 0.603 | 15.1% | 0.235 | 33839 |
| log-probability margin, target vs draft token | 0.585 | 0.573 to 0.595 | 13.9% | 0.233 | 33839 |
| logit margin, target vs draft token | 0.585 | 0.573 to 0.595 | 13.9% | 0.233 | 33839 |
| rank of the draft token for the target  [top-k] | 0.561 | 0.553 to 0.570 | 1.2% | 0.202 | 33839 |
| draft confidence in its token | 0.544 | 0.533 to 0.554 | 8.8% | 0.222 | 33839 |
| target entropy, top 3  [FLy, code] | 0.541 | 0.531 to 0.554 | 11.2% | 0.218 | 33839 |
| target confidence, max p  [JuDi gate] | 0.537 | 0.528 to 0.550 | 8.1% | 0.218 | 33839 |
| draft entropy (low = risky) | 0.529 | 0.517 to 0.540 | 8.3% | 0.217 | 33839 |
| target entropy (low = risky) | 0.521 | 0.508 to 0.534 | 6.4% | 0.214 | 33839 |
| target entropy, normalised  [FLy, paper] | 0.521 | 0.508 to 0.534 | 6.4% | 0.214 | 33839 |
| random score (orientation reversed) | 0.498 | 0.490 to 0.505 | 9.6% | 0.163 | 33839 |
