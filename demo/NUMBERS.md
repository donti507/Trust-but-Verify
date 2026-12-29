# Numerical sources

Paper settings and controls

- Figure 1 and stages 1–4 label the pipeline. V1–V7 identify the verifier families. K = 5, registered λ̂ = 9.55 and α = 0.05 are paper settings.
- Critical 100, major 10, minor 0.2, r = 1 and Γ = 100 come from the cost configuration and policy loader. Severity follows the feature builder.
- The illustrative log control runs from 0.1 to 100, with ticks at 0.1, 1, 10 and 100. It displays the selected λ. Thresholds are λ × r / c, giving 0.0955, 0.955 and 47.75 at reset. Probabilities range from 0 to 1.
- Accepted error counts and review counts are recomputed from the field decisions. Review when p̂ × c exceeds λ × r. Sum the accepted error costs, cap at 100 and divide by 100. A single critical error gives loss 1.

Each section below identifies its source. For illustrative cases, text, sample values, gold and risks are authored examples. Normalised outputs use the project parser. Offsets are zero-based, end-exclusive character positions in the displayed source. Agreement is the modal count out of five. Percentages in the text become decimal rates. The table gives results at reset. Other slider positions use the same arithmetic.

## Fixed rate · Illustrative

Illustrative confirmation quantities include the USD 10,000,000 notional, 30/360 day count and the street number 1. Quarterly normalises to 3M, monthly to 1M.

Illustrative quarterly accruals are 10,000,000 × 4.25% / 4 = 106,250 and 10,000,000 × 5.25% / 4 = 131,250.

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 5.25%, 5.25%, 5.25%, 4.25%, 4.25% | 3 | 237–242 | 0.0525 | 0.0425 | 0.32 | 100.0 | 32 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | 118–128 | 10000000.0 | 10000000.0 | 0.012 | 100.0 | 1.2 |
| Payer (fixed leg) | Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank | 5 | 71–81 | Alpha Bank | Alpha Bank | 0.047 | 100.0 | 4.7 |
| Receiver (fixed leg) | Beta Corp, Beta Corp, Beta Corp, Beta Corp, Beta Corp | 5 | 92–101 | Beta Corp | Beta Corp | 0.036 | 100.0 | 3.6 |
| Payment frequency (fixed leg) | Quarterly, Quarterly, Quarterly, Quarterly, Quarterly | 5 | 166–175 | 3M | 3M | 0.06 | 10.0 | 0.6 |
| Notice address | 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street | 5 | 268–284 | 1 Example Street | 1 Example Street | 0.08 | 0.2 | 0.016 |

Reviews 1 · accepted errors 0 · total error cost 0 · loss 0.

## Notice address · Illustrative

Illustrative confirmation quantities include the USD 10,000,000 notional, 30/360 day count and the street number 1. Quarterly normalises to 3M, monthly to 1M.

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 3.50%, 3.50%, 3.50%, 3.50%, 3.50% | 5 | 141–146 | 0.035 | 0.035 | 0.024 | 100.0 | 2.4 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | 118–128 | 10000000.0 | 10000000.0 | 0.012 | 100.0 | 1.2 |
| Payer (fixed leg) | Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank | 5 | 71–81 | Alpha Bank | Alpha Bank | 0.047 | 100.0 | 4.7 |
| Receiver (fixed leg) | Beta Corp, Beta Corp, Beta Corp, Beta Corp, Beta Corp | 5 | 92–101 | Beta Corp | Beta Corp | 0.036 | 100.0 | 3.6 |
| Payment frequency (fixed leg) | Quarterly, Quarterly, Quarterly, Quarterly, Quarterly | 5 | 166–175 | 3M | 3M | 0.06 | 10.0 | 0.6 |
| Notice address | 1 Example St., 1 Example St., 1 Example St., 1 Example St., 1 Example Street | 4 | — | 1 Example St. | 1 Example Street | 0.99 | 0.2 | 0.198 |

Reviews 0 · accepted errors 1 · total error cost 0.2 · loss 0.002.

## Payment frequency · Illustrative

Illustrative confirmation quantities include the USD 10,000,000 notional, 30/360 day count and the street number 1. Quarterly normalises to 3M, monthly to 1M.

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 4.00%, 4.00%, 4.00%, 4.00%, 4.00% | 5 | 141–146 | 0.04 | 0.04 | 0.024 | 100.0 | 2.4 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | 118–128 | 10000000.0 | 10000000.0 | 0.012 | 100.0 | 1.2 |
| Payer (fixed leg) | Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank | 5 | 71–81 | Alpha Bank | Alpha Bank | 0.047 | 100.0 | 4.7 |
| Receiver (fixed leg) | Beta Corp, Beta Corp, Beta Corp, Beta Corp, Beta Corp | 5 | 92–101 | Beta Corp | Beta Corp | 0.036 | 100.0 | 3.6 |
| Payment frequency (fixed leg) | each month, each month, each month, each month, each month | 5 | 166–176 | — | 1M | 0.98 | 10.0 | 9.8 |
| Notice address | 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street | 5 | 220–236 | 1 Example Street | 1 Example Street | 0.08 | 0.2 | 0.016 |

Reviews 1 · accepted errors 0 · total error cost 0 · loss 0.

## Swapped parties · Illustrative

Illustrative confirmation quantities include the USD 10,000,000 notional, 30/360 day count and the street number 1. Quarterly normalises to 3M, monthly to 1M.

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 3.75%, 3.75%, 3.75%, 3.75%, 3.75% | 5 | 141–146 | 0.0375 | 0.0375 | 0.024 | 100.0 | 2.4 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | 118–128 | 10000000.0 | 10000000.0 | 0.012 | 100.0 | 1.2 |
| Payer (fixed leg) | Beta Corp, Beta Corp, Beta Corp, Beta Corp, Beta Corp | 5 | 92–101 | Beta Corp | Alpha Bank | 0.047 | 100.0 | 4.7 |
| Receiver (fixed leg) | Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank | 5 | 71–81 | Alpha Bank | Beta Corp | 0.036 | 100.0 | 3.6 |
| Payment frequency (fixed leg) | Quarterly, Quarterly, Quarterly, Quarterly, Quarterly | 5 | 166–175 | 3M | 3M | 0.06 | 10.0 | 0.6 |
| Notice address | 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street | 5 | 219–235 | 1 Example Street | 1 Example Street | 0.08 | 0.2 | 0.016 |

Reviews 0 · accepted errors 2 · total error cost 200 · loss 1.

## Missing evidence · Illustrative

Illustrative confirmation quantities include the USD 10,000,000 notional, 30/360 day count and the street number 1. Quarterly normalises to 3M, monthly to 1M.

| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |
|---|---|---:|---|---|---|---:|---:|---:|
| Fixed rate (fixed leg) | 4.50%, 4.50%, 4.50%, 4.50%, 4.50% | 5 | 141–146 | 0.045 | 0.045 | 0.024 | 100.0 | 2.4 |
| Notional amount (fixed leg) | 10,000,000, 10,000,000, 10,000,000, 10,000,000, 10,000,000 | 5 | — | 10000000.0 | 10000000.0 | 0.17 | 100.0 | 17 |
| Payer (fixed leg) | Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank, Alpha Bank | 5 | 71–81 | Alpha Bank | Alpha Bank | 0.047 | 100.0 | 4.7 |
| Receiver (fixed leg) | Beta Corp, Beta Corp, Beta Corp, Beta Corp, Beta Corp | 5 | 92–101 | Beta Corp | Beta Corp | 0.036 | 100.0 | 3.6 |
| Payment frequency (fixed leg) | Quarterly, Quarterly, Quarterly, Quarterly, Quarterly | 5 | 166–175 | 3M | 3M | 0.06 | 10.0 | 0.6 |
| Notice address | 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street, 1 Example Street | 5 | 219–235 | 1 Example Street | 1 Example Street | 0.08 | 0.2 | 0.016 |

Reviews 1 · accepted errors 0 · total error cost 0 · loss 0.
