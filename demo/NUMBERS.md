# Numerical sources

Paper settings and controls

- Figure 1 and stages 1–4 label the pipeline. V1–V7 identify the verifier families. K = 5, registered λ̂ = 9.55 and α = 0.05 are paper settings.
- Critical 100, major 10, minor 0.2, r = 1 and Γ = 100 come from the cost configuration and policy loader. Severity follows the feature builder.
- The illustrative log control runs from 0.1 to 100, with ticks at 0.1, 1, 10 and 100. It displays the selected λ. Thresholds are λ × r / c, giving 0.0955, 0.955 and 47.75 at reset. Probabilities range from 0 to 1.
- Accepted error counts and review counts are recomputed from the field decisions. Review when p̂ × c exceeds λ × r. Sum the accepted error costs, cap at 100 and divide by 100. A single critical error gives loss 1.

Each section below identifies its source. For illustrative cases, text, sample values, gold and risks are authored examples. Normalised outputs use the project parser. Offsets are zero-based, end-exclusive character positions in the displayed source. Agreement is the modal count out of five. Percentages in the text become decimal rates. The table gives results at reset. Other slider positions use the same arithmetic.

## Figure 1 confirmation · Illustrative

Illustrative switch points: fixed rate is accepted at λ ≥ 31. Payment frequency and both party assignments are accepted at λ ≥ 4. Below 4, document loss is 0.

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 3.25%, 3.25%, 3.25%, 3.25%, 3.25% | 5 | 37–42 | 0.0325 | 0.0325 | 0.31 | 100.0 | 31 |
| Notice address | Attn. Swaps Desk, 1 Example Plaza, New York, Attn. Swaps Desk, 1 Example Plaza, New York, Attn. Swaps Desk, 1 Example Plaza, New York, Attn. Swaps Desk, 1 Example Plaza, New York, Attn. Swaps Desk, 1 Example Plaza, New York | 5 | 234–277 | Attn. Swaps Desk, 1 Example Plaza, New York | Attn. Swaps Desk, 1 Example Plaza, New York | 0.08 | 0.2 | 0.016 |
| Payment frequency (floating leg) | each month, each month, each month, each month, each month | 5 | 210–220 | — | 1M | 0.4 | 10.0 | 4 |
| Payer (fixed leg) | Party B, Party B, Party B, Party B, Party B | 5 | 161–168 | Party B | Party A | 0.04 | 100.0 | 4 |
| Receiver (fixed leg) | Party A, Party A, Party A, Party A, Party A | 5 | 119–126 | Party A | Party B | 0.04 | 100.0 | 4 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | 14–24 | 10000000.0 | 10000000.0 | 0.012 | 100.0 | 1.2 |

Reviews 1 · accepted errors 3 · total error cost 210 · loss 1.

## Missing evidence · Illustrative

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 4.50%, 4.50%, 4.50%, 4.50%, 4.50% | 5 | 141–146 | 0.045 | 0.045 | 0.024 | 100.0 | 2.4 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | — | 10000000.0 | 10000000.0 | 0.17 | 100.0 | 17 |
| Payer (fixed leg) | Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank | 5 | 71–81 | Alpha Bank | Alpha Bank | 0.047 | 100.0 | 4.7 |
| Receiver (fixed leg) | Beta Corp, Beta Corp, Beta Corp, Beta Corp, Beta Corp | 5 | 92–101 | Beta Corp | Beta Corp | 0.036 | 100.0 | 3.6 |
| Payment frequency (fixed leg) | Quarterly, Quarterly, Quarterly, Quarterly, Quarterly | 5 | 166–175 | 3M | 3M | 0.06 | 10.0 | 0.6 |
| Notice address | 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street | 5 | 219–235 | 1 Example Street | 1 Example Street | 0.08 | 0.2 | 0.016 |

Reviews 1 · accepted errors 0 · total error cost 0 · loss 0.
