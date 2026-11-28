# dataset-license-gate

[![tests](https://github.com/akashsharma31/dataset-license-gate/actions/workflows/tests.yml/badge.svg)](https://github.com/akashsharma31/dataset-license-gate/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.9%2B-blue)
![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![license](https://img.shields.io/badge/license-MIT-green)

Sorts dataset sources into **allowed**, **blocked** and **needs review** by licence, before anything reaches a training set.

When you source data from the web for LLM training, every source comes with its licence written a different way: "CC BY 4.0", "cc-by-4.0", "Creative Commons Attribution 4.0 International". The rule is simple (permissive licences in, share-alike and non-commercial out), but applying it by eye across hundreds of rows is where mistakes happen. This tool normalises each licence to its SPDX id and applies the policy the same way every time. Anything it cannot identify goes to a human. It never guesses.

## Example

`examples/sources.csv`:

```csv
name,url,license
city-air-quality-2023,https://example.org/air,CC BY 4.0
rainfall-daily,https://example.org/rain,Creative Commons Attribution 4.0 International
energy-prices,https://example.org/energy,cc-by-sa-4.0
crop-yields,https://example.org/crops,"Apache License, Version 2.0"
census-extract,https://example.org/census,CC BY-NC 4.0
shipping-volumes,https://example.org/ship,
traffic-counts,https://example.org/traffic,public domain (CC0)
bird-survey,https://example.org/birds,Open Data Commons Attribution
```

```console
$ dataset-license-gate examples/sources.csv
ALLOWED  city-air-quality-2023        CC-BY-4.0 is allowed
ALLOWED  rainfall-daily               CC-BY-4.0 is allowed
BLOCKED  energy-prices                CC-BY-SA-4.0 is blocked by policy
ALLOWED  crop-yields                  Apache-2.0 is allowed
BLOCKED  census-extract               CC-BY-NC-4.0 is blocked by policy
REVIEW   shipping-volumes             no licence given
ALLOWED  traffic-counts               CC0-1.0 is allowed
REVIEW   bird-survey                  unrecognised licence 'Open Data Commons Attribution'

4 allowed, 2 blocked, 2 need review
```

Exit code 1 means something was blocked. Add `--strict` to fail on review rows too, and `--out report.csv` to write the decisions next to the original columns.

## Default policy

| Status | Licences |
| --- | --- |
| allowed | CC-BY-4.0, CC-BY-3.0, CC0-1.0, MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, PDDL-1.0, ODC-By-1.0 |
| blocked | any CC-BY-SA, CC-BY-NC or CC-BY-ND, GPL-3.0, ODbL-1.0, proprietary / all rights reserved |
| review | a missing licence, an unrecognised one, a CC licence with no version, or a known licence the policy does not list |

Use your own policy with `--policy policy.json`:

```json
{
  "allow": ["CC0-1.0", "MIT", "Apache-2.0"],
  "block": ["proprietary", "GPL-3.0"],
  "block_prefixes": ["CC-BY-SA", "CC-BY-NC", "CC-BY-ND"]
}
```

## Limits

This checks the licence a source declares. It does not check whether the declaration is true, whether parts of the dataset carry other terms, or what your own legal team requires. It is a first gate that makes the obvious calls consistently and sends everything else to a person. It is not legal advice.

## Python API

```python
from license_gate import decide

decide("Creative Commons Attribution-ShareAlike 4.0")
# Decision(status='blocked', spdx='CC-BY-SA-4.0', reason='CC-BY-SA-4.0 is blocked by policy')
```

## Development

```bash
pip install -e ".[test]"
pytest
```

MIT licence.
