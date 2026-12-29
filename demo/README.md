# Trust but Verify · reviewer guide

Double-click **index.html** in a browser. Keep the two adjacent folders with it.
No installation, server, credentials or network connection is needed. The
screenshot shows the opening state. All five confirmations in this copy are
**illustrative**. No real filings or measured model results are included.

## Try the four Figure 1 cases

- **Fixed rate** starts at λ = 9.55. The extractor selects the indicative rate.
  V5 flags a mismatch, and the selector sends the field for review. Move λ
  above 32 to accept the error and watch document loss reach 1.
- **Notice address** has a high error probability but costs just 0.2.
  At the registered threshold it is accepted for every possible probability.
- **Payment frequency** quotes “each month”. The normaliser rejects it,
  so it counts as an error against the monthly gold value.
- **Swapped parties** illustrates the blind spot. Both names appear and the
  trade remains internally consistent. The checks pass despite the reversal.
  Lower λ to send both fields for review.

Use **More examples** to see a prediction without a cited span. **Reset** restores
the registered threshold. The slider setting carries across cases.

## Read the panels

1. **Confirmation** highlights the selected field’s cited text. Choose any row
   under the confirmation to inspect its decision.
2. **LLM extraction** shows five samples. The outlined first sample supplies
   the prediction. Agreement counts the most frequent normalised value.
3. **Normaliser & verifiers** compares the prediction to gold and explains
   each rule. NONE means the rule is silent. UNDET means evidence is insufficient.
4. **Selector & decision** accepts when expected error cost does not exceed
   the scaled review cost, including ties. Gold affects the loss calculation
   only. Document loss sums the costs of accepted errors, caps the sum at
   the budget and divides by that budget.

The CRC guarantee is marginal over exchangeable documents. It does not apply
separately to each field or to arbitrary slider settings. See **NUMBERS.md**
for the sources, input values and arithmetic. The data in **data/docs.json**
is mirrored in **assets/docs.js** for offline browser access.
