# Probability normalization contract

The backend's `normalize_probability` helper accepts numeric values and
numeric strings, rejects booleans and non-finite values, and returns a number
clamped to the closed interval [0, 1].

## Input convention

- Values from 0 through 1 are treated as fractional probabilities.
- Values greater than 1 are interpreted as percentages and divided by 100.
- Negative values are clamped to 0.
- Percent-style values above 100 are clamped to 1.
- The exact value 1 means 100% (not 1%); this is an intentional compatibility
  convention because a bare `1` is otherwise ambiguous.

## Invalid inputs

The helper rejects `None`, booleans, blank strings, unsupported types,
unparseable strings, NaN, and positive or negative infinity. These values must
not leak into serialized prediction responses or downstream threshold logic.

## Verification

Run the project tests from the repository root:

```bash
python -m unittest discover -s tests
```

The focused regression tests cover boolean types, non-finite values, clamping,
and the 1.0 fraction/percentage boundary. Keep the convention stable unless
the API contract is deliberately versioned.
