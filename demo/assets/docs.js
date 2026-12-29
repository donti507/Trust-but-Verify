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
  "docs": [
    {
      "title": "Fixed rate",
      "focus": "fixed_leg.fixed_rate",
      "source": "Illustrative",
      "text": "Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\nFixed leg\nPayer: Alpha Bank\nReceiver: Beta Corp\nNotional (USD): 10,000,000\nFixed rate: 4.25%\nPayment frequency: Quarterly\nDay count: 30/360\nFixed amount: USD 106,250\nIndicative rate: 5.25%\n\nNotices\nNotice address: 1 Example Street",
      "fields": [
        {
          "path": "fixed_leg.fixed_rate",
          "name": "Fixed rate (fixed leg)",
          "samples": [
            "5.25%",
            "5.25%",
            "5.25%",
            "4.25%",
            "4.25%"
          ],
          "value": 0.0525,
          "span": [
            237,
            242
          ],
          "rejection": null,
          "agreement": 3,
          "checks": [
            {
              "rule": "V1",
              "status": "PASS",
              "reason": "Valid field type and format."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Value matches the cited text."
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
              "reason": "Stated amount does not recompute. USD 106,250 vs 131,250."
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
          "p": 0.32,
          "gold": 0.0425,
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
            118,
            128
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
              "reason": "Value matches the cited text."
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
              "reason": "Stated amount does not recompute. USD 106,250 vs 131,250."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
            268,
            284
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
              "reason": "Value matches the cited text."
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
    },
    {
      "title": "Notice address",
      "focus": "notice_address",
      "source": "Illustrative",
      "text": "Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\nFixed leg\nPayer: Alpha Bank\nReceiver: Beta Corp\nNotional (USD): 10,000,000\nFixed rate: 3.50%\nPayment frequency: Quarterly\nDay count: 30/360\n\nNotices\nNotice address: 1 Example Street",
      "fields": [
        {
          "path": "fixed_leg.fixed_rate",
          "name": "Fixed rate (fixed leg)",
          "samples": [
            "3.50%",
            "3.50%",
            "3.50%",
            "3.50%",
            "3.50%"
          ],
          "value": 0.035,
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
              "reason": "Value matches the cited text."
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
          "gold": 0.035,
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
          "span": [
            118,
            128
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
              "reason": "Value matches the cited text."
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
          "p": 0.012,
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
            "1 Example St.",
            "1 Example St.",
            "1 Example St.",
            "1 Example St.",
            "1 Example Street"
          ],
          "value": "1 Example St.",
          "span": null,
          "rejection": null,
          "agreement": 4,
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
          "p": 0.99,
          "gold": "1 Example Street",
          "error": true,
          "severity": "minor",
          "cost": 0.2,
          "review": 1.0
        }
      ]
    },
    {
      "title": "Payment frequency",
      "focus": "fixed_leg.payment_frequency",
      "source": "Illustrative",
      "text": "Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\nFixed leg\nPayer: Alpha Bank\nReceiver: Beta Corp\nNotional (USD): 10,000,000\nFixed rate: 4.00%\nPayment frequency: each month\nDay count: 30/360\n\nNotices\nNotice address: 1 Example Street",
      "fields": [
        {
          "path": "fixed_leg.fixed_rate",
          "name": "Fixed rate (fixed leg)",
          "samples": [
            "4.00%",
            "4.00%",
            "4.00%",
            "4.00%",
            "4.00%"
          ],
          "value": 0.04,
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
              "reason": "Value matches the cited text."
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
          "gold": 0.04,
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
          "span": [
            118,
            128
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
              "reason": "Value matches the cited text."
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
          "p": 0.012,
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
            "each month",
            "each month",
            "each month",
            "each month",
            "each month"
          ],
          "value": null,
          "span": [
            166,
            176
          ],
          "rejection": "Unsupported frequency: 'each month'",
          "agreement": 5,
          "checks": [
            {
              "rule": "V1",
              "status": "HARD",
              "reason": "Required term missing or invalid."
            },
            {
              "rule": "V2",
              "status": "UNDET",
              "reason": "No value to ground."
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
          "p": 0.98,
          "gold": "1M",
          "error": true,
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
            220,
            236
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
              "reason": "Value matches the cited text."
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
    },
    {
      "title": "Swapped parties",
      "focus": "fixed_leg.payer",
      "source": "Illustrative",
      "text": "Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\nFixed leg\nPayer: Alpha Bank\nReceiver: Beta Corp\nNotional (USD): 10,000,000\nFixed rate: 3.75%\nPayment frequency: Quarterly\nDay count: 30/360\n\nNotices\nNotice address: 1 Example Street",
      "fields": [
        {
          "path": "fixed_leg.fixed_rate",
          "name": "Fixed rate (fixed leg)",
          "samples": [
            "3.75%",
            "3.75%",
            "3.75%",
            "3.75%",
            "3.75%"
          ],
          "value": 0.0375,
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
              "reason": "Value matches the cited text."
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
          "gold": 0.0375,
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
          "span": [
            118,
            128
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
              "reason": "Value matches the cited text."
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
          "p": 0.012,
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
              "reason": "Both parties are present."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Both names occur in the text."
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
              "reason": "Amounts are unchanged."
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
          "p": 0.047,
          "gold": "Alpha Bank",
          "error": true,
          "severity": "critical",
          "cost": 100.0,
          "review": 1.0
        },
        {
          "path": "fixed_leg.receiver",
          "name": "Receiver (fixed leg)",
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
              "reason": "Both parties are present."
            },
            {
              "rule": "V2",
              "status": "PASS",
              "reason": "Both names occur in the text."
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
              "reason": "Amounts are unchanged."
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
          "p": 0.036,
          "gold": "Beta Corp",
          "error": true,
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
              "reason": "Value matches the cited text."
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
