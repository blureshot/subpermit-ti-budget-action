# Tenant improvement permit budget

Flag incomplete commercial permit exports and valuation outliers.

## Input and scope

CSV requires permit_id,address,valuation on every row. Use positive decimal amounts with up to 15 integer digits and two fractional digits, no grouping or currency symbols. Quote addresses containing commas. The configurable max-valuation ceiling defaults to 10000000 in the same currency as the export. Adjust it for your project size.

## Workflow

Set path to the input in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/subpermit-ti-budget-action@v1
        id: audit
        with:
          path: data/input.csv
          max-valuation: "10000000"
```

## Local check

```sh
python3 check.py tests/sample.csv
python3 -m unittest discover -s tests -v
```

## Reference

[SubPermits](https://subpermits.com/) | [Usage guide](https://blureshot.github.io/subpermit-ti-budget-action/)

MIT license. See [LICENSE](LICENSE).
