# Trust but Verify · reviewer guide

Double-click **index.html** in a browser. Keep the two adjacent folders with it.
No installation, server, credentials or network connection is needed. The
screenshot shows the opening state. Both confirmations in this copy are
**illustrative**. No real filings or measured model results are included.

## Try the four Figure 1 cases

The four buttons select fields in the same illustrative confirmation. At reset
(λ̂ = 9.55) one field goes to review. Three accepted errors cost 210 in total,
so the capped document loss is 1.

- **Fixed rate** is correctly extracted as 3.25%. V5 flags the stated amount
  of USD 412,500 against the recomputed USD 162,500. The field goes to review
  below λ = 31 and is accepted at 31.
- **Notice address** is correct. At reset even the largest possible error
  probability would be accepted because the field costs only 0.2.
- **Payment frequency** on the floating leg quotes “each month”. The strict
  normaliser rejects it. Gold is 1M, so accepting this field adds 10.
- **Swapped parties** shows a fixed-leg payer and receiver reversal. All
  seven checks pass. Both errors are accepted at reset, adding 100 each.

At λ = 4 the frequency and both party assignments are accepted on a tie.
Below 4 all three go to review and the document loss falls to 0.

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
