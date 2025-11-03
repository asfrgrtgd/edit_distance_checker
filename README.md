# edit_distance_checker

Python + uv tooling to normalize the sample/result texts and report Levenshtein distances.

## Run

```
uv run python src/normalize.py --export-sample outputs/sample.json --output outputs/distances.json --comparison outputs/comparison.json
```

Reference data lives in `data/reference/`, samples in `data/sample/`, and results land in `outputs/`.  
`outputs/sample.json` stores the normalized sample text, while `outputs/comparison.json` lines up normalized reference/sample pairs for spot-checking.
