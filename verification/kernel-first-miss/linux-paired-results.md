# Linux Release: cached fallback after a first speculative miss

Both drivers use Loom `4f88701284d83c6115c7da846fa877e6454714c0`, the same regression-test source and benchmark harness, Telegram inputs at `145a0c62ee72b79990e055803caa0565c8760a78`, and the benchmark reference at `736a000d595696b55a3b742a524250ce13be2370`. The candidate adds only `production.patch` to the measured code. Same x86-64 Linux runtime and Callgrind, 24 whole-process `Ir` counts (A/B/B/A per workload, with 0, 1 and 4 measured repetitions).

| Workload | First measured iteration after warm-up | Additional iteration, average within each run |
|---|---:|---:|
| `composer-first-letter-10` | 66,704,074 → 62,569,292 (-6.199%) | 66,703,774 → 62,532,371 (-6.254%) |
| `search-letter-none-10` | 44,015,365 → 44,017,674 (+0.005%) | 44,020,876 → 44,009,885 (-0.025%) |

Figures use the median of two samples per side. The first is not process-cold: it subtracts the matching zero-repeat run, including warm-up. These are instruction estimates, not wall time, a GPUI scene, a macOS result or an Arena record. The search deltas are within run-to-run variation. Output digests match for both measured workloads and the 11 additional digest-only controls.

Focused XCTest with Release objects: candidate 17/17; baseline 16/17, failing only `testALaterViewLeavesAWrongGuessAfterOneMiss` as expected. The full SwiftPM run was not completed.

## Raw counts and output digests

```json
{
  "composer-first-letter-10": {
    "baseline": {
      "hashes": [
        "51ac7d1d8adf60b2",
        "149643c1105e4c09",
        "51ac7d1d8adf60b2",
        "149643c1105e4c09"
      ],
      "counts": [
        {
          "0": 2843953588,
          "1": 2910646804,
          "4": 3110744758
        },
        {
          "0": 2843932320,
          "1": 2910647252,
          "4": 3110771939
        }
      ],
      "first": [
        66693216,
        66714932
      ],
      "slopes": [
        66699318.0,
        66708229.0
      ]
    },
    "candidate": {
      "hashes": [
        "51ac7d1d8adf60b2",
        "149643c1105e4c09",
        "51ac7d1d8adf60b2",
        "149643c1105e4c09"
      ],
      "counts": [
        {
          "0": 2839883588,
          "1": 2902453531,
          "4": 3090143899
        },
        {
          "0": 2839883802,
          "1": 2902452444,
          "4": 3089956304
        }
      ],
      "first": [
        62569943,
        62568642
      ],
      "slopes": [
        62563456.0,
        62501286.666666664
      ]
    },
    "instruction_delta_percent": -6.253622468100206,
    "first_instruction_delta_percent": -6.198694100753121,
    "first_is_post_warmup": true
  },
  "search-letter-none-10": {
    "baseline": {
      "hashes": [
        "c501fffd4cdb1e73",
        "fa8bbd28f3838fb5",
        "c501fffd4cdb1e73",
        "fa8bbd28f3838fb5"
      ],
      "counts": [
        {
          "0": 1960502604,
          "1": 2004519385,
          "4": 2136580528
        },
        {
          "0": 1960495737,
          "1": 2004509686,
          "4": 2136573802
        }
      ],
      "first": [
        44016781,
        44013949
      ],
      "slopes": [
        44020381.0,
        44021372.0
      ]
    },
    "candidate": {
      "hashes": [
        "c501fffd4cdb1e73",
        "fa8bbd28f3838fb5",
        "c501fffd4cdb1e73",
        "fa8bbd28f3838fb5"
      ],
      "counts": [
        {
          "0": 1960508536,
          "1": 2004524054,
          "4": 2136564575
        },
        {
          "0": 1960499224,
          "1": 2004519054,
          "4": 2136537843
        }
      ],
      "first": [
        44015518,
        44019830
      ],
      "slopes": [
        44013507.0,
        44006263.0
      ]
    },
    "instruction_delta_percent": -0.024968834957206365,
    "first_instruction_delta_percent": 0.005245895382222088,
    "first_is_post_warmup": true
  }
}
```

## Output-only controls

```tsv
search-letter-four-10	443f18edab9c1b65
search-letter-ten-10	df7356e693ac1e75
list-search-forum-10	7730799f3f56bfa5
list-typing-10	47343f5b9ff4dca5
change-holds-50	537e604981bc4075
change-misses-once-50	537e604981bc4075
change-alternates-50	537e604981bc4075
change-one-in-five-50	537e604981bc4075
change-always-misses-50	537e604981bc4075
composer-first-letter-4	3b178ca5d3772e11
composer-first-letter-50	8171c77736257d29
```
