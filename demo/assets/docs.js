const DATA = {
  "costs": {
    "critical": 100.0,
    "major": 10.0,
    "minor": 0.2
  },
  "review": 1.0,
  "budget": 100.0,
  "registered": 9.55,
  "alpha": 0.05,
  "k": 5,
  "presets": [
    {
      "title": "Fixed rate",
      "path": "fixed_leg.fixed_rate"
    },
    {
      "title": "Notice address",
      "path": "notice_address"
    },
    {
      "title": "Payment frequency",
      "path": "floating_leg.payment_frequency"
    },
    {
      "title": "Swapped parties",
      "path": "fixed_leg.payer"
    }
  ],
  "docs": [
    {
      "title": "Figure 1 confirmation",
      "focus": "fixed_leg.fixed_rate",
      "source": "Illustrative",
      "text": "Notional: USD 10,000,000\nFixed Rate: 3.25% per annum\nFixed Amount: USD 412,500\n(semi-annual, 30/360)\nFixed Rate Payer: Party A (Alpha Bank)\nFloating Rate Payer: Party B (Beta Corp)\nFloating Amounts are payable each month.\nNotices to: Attn. Swaps Desk, 1 Example Plaza, New York",
      "fields": [
        {
          "path": "fixed_leg.fixed_rate",
          "name": "Fixed rate (fixed leg)",
          "samples": [
            "3.25%",
            "3.25%",
            "3.25%",
            "3.25%",
            "3.25%"
          ],
          "value": 0.0325,
          "span": [
            37,
            42
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "HARD",
              "reason": "10M x 3.25% x 0.5 = 162,500 != 412,500 stated"
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.31,
          "gold": 0.0325,
          "error": false,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "notice_address",
          "name": "Notice address",
          "samples": [
            "Attn. Swaps Desk, 1 Example Plaza, New York",
            "Attn. Swaps Desk, 1 Example Plaza, New York",
            "Attn. Swaps Desk, 1 Example Plaza, New York",
            "Attn. Swaps Desk, 1 Example Plaza, New York",
            "Attn. Swaps Desk, 1 Example Plaza, New York"
          ],
          "value": "Attn. Swaps Desk, 1 Example Plaza, New York",
          "span": [
            234,
            277
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.08,
          "gold": "Attn. Swaps Desk, 1 Example Plaza, New York",
          "error": false,
          "severity": "minor",
          "cost": 0.2,
          "review": 1.0
        },
        {
          "path": "floating_leg.payment_frequency",
          "name": "Payment frequency (floating leg)",
          "samples": [
            "each month",
            "each month",
            "each month",
            "each month",
            "each month"
          ],
          "value": null,
          "span": [
            210,
            220
          ],
          "rejection": "Unsupported frequency: 'each month'",
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "HARD",
              "reason": "not a CDM period form"
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.4,
          "gold": "1M",
          "error": true,
          "severity": "major",
          "cost": 10.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.payer",
          "name": "Payer (fixed leg)",
          "samples": [
            "Party B",
            "Party B",
            "Party B",
            "Party B",
            "Party B"
          ],
          "value": "Party B",
          "span": [
            161,
            168
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Both parties are present."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "The cited alias appears in the text."
            },
            {
              "rule": "V3",
              "status": "PASS",
              "reason": "Dates remain in order."
            },
            {
              "rule": "V4",
              "status": "PASS",
              "reason": "Schedule is unchanged."
            },
            {
              "rule": "V5",
              "status": "PASS",
              "reason": "Party assignment leaves amounts unchanged."
            },
            {
              "rule": "V6",
              "status": "PASS",
              "reason": "Both legs still mirror each other."
            },
            {
              "rule": "V7",
              "status": "PASS",
              "reason": "Market conventions are unchanged."
            }
          ],
          "p": 0.04,
          "gold": "Party A",
          "error": true,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.receiver",
          "name": "Receiver (fixed leg)",
          "samples": [
            "Party A",
            "Party A",
            "Party A",
            "Party A",
            "Party A"
          ],
          "value": "Party A",
          "span": [
            119,
            126
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Both parties are present."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "The cited alias appears in the text."
            },
            {
              "rule": "V3",
              "status": "PASS",
              "reason": "Dates remain in order."
            },
            {
              "rule": "V4",
              "status": "PASS",
              "reason": "Schedule is unchanged."
            },
            {
              "rule": "V5",
              "status": "PASS",
              "reason": "Party assignment leaves amounts unchanged."
            },
            {
              "rule": "V6",
              "status": "PASS",
              "reason": "Both legs still mirror each other."
            },
            {
              "rule": "V7",
              "status": "PASS",
              "reason": "Market conventions are unchanged."
            }
          ],
          "p": 0.04,
          "gold": "Party B",
          "error": true,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.notional_amount",
          "name": "Notional amount (fixed leg)",
          "samples": [
            "10,000,000",
            "10,000,000",
            "10,000,000",
            "10,000,000",
            "10,000,000"
          ],
          "value": 10000000.0,
          "span": [
            14,
            24
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.012,
          "gold": 10000000.0,
          "error": false,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        }
      ]
    },
    {
      "title": "Missing evidence",
      "focus": "fixed_leg.notional_amount",
      "source": "Illustrative",
      "text": "Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\nFixed leg\nPayer: Alpha Bank\nReceiver: Beta Corp\nNotional (USD): 10,000,000\nFixed rate: 4.50%\nPayment frequency: Quarterly\nDay count: 30/360\n\nNotices\nNotice address: 1 Example Street",
      "fields": [
        {
          "path": "fixed_leg.fixed_rate",
          "name": "Fixed rate (fixed leg)",
          "samples": [
            "4.50%",
            "4.50%",
            "4.50%",
            "4.50%",
            "4.50%"
          ],
          "value": 0.045,
          "span": [
            141,
            146
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "UNDET",
              "reason": "No fixed amount stated in the text."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.024,
          "gold": 0.045,
          "error": false,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.notional_amount",
          "name": "Notional amount (fixed leg)",
          "samples": [
            "10,000,000",
            "10,000,000",
            "10,000,000",
            "10,000,000",
            "10,000,000"
          ],
          "value": 10000000.0,
          "span": null,
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "UNDET",
              "reason": "No evidence span cited."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "UNDET",
              "reason": "No fixed amount stated in the text."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.17,
          "gold": 10000000.0,
          "error": false,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.payer",
          "name": "Payer (fixed leg)",
          "samples": [
            "Alpha Bank",
            "Alpha Bank",
            "Alpha Bank",
            "Alpha Bank",
            "Alpha Bank"
          ],
          "value": "Alpha Bank",
          "span": [
            71,
            81
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "PASS",
              "reason": "Payer is the other leg’s receiver."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.047,
          "gold": "Alpha Bank",
          "error": false,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.receiver",
          "name": "Receiver (fixed leg)",
          "samples": [
            "Beta Corp",
            "Beta Corp",
            "Beta Corp",
            "Beta Corp",
            "Beta Corp"
          ],
          "value": "Beta Corp",
          "span": [
            92,
            101
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.036,
          "gold": "Beta Corp",
          "error": false,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.payment_frequency",
          "name": "Payment frequency (fixed leg)",
          "samples": [
            "Quarterly",
            "Quarterly",
            "Quarterly",
            "Quarterly",
            "Quarterly"
          ],
          "value": "3M",
          "span": [
            166,
            175
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.06,
          "gold": "3M",
          "error": false,
          "severity": "major",
          "cost": 10.0,
          "review": 1.0
        },
        {
          "path": "notice_address",
          "name": "Notice address",
          "samples": [
            "1 Example Street",
            "1 Example Street",
            "1 Example Street",
            "1 Example Street",
            "1 Example Street"
          ],
          "value": "1 Example Street",
          "span": [
            219,
            235
          ],
          "rejection": null,
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Quoted text found."
            },
            {
              "rule": "V3",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V4",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V5",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V6",
              "status": "NONE",
              "reason": "No check for this field."
            },
            {
              "rule": "V7",
              "status": "NONE",
              "reason": "No check for this field."
            }
          ],
          "p": 0.08,
          "gold": "1 Example Street",
          "error": false,
          "severity": "minor",
          "cost": 0.2,
          "review": 1.0
        }
      ]
    }
  ]
};
