# Contributing

## Branching

Create a feature branch from `develop` or `main`.

```bash
git checkout -b feature/booking-improvement
```

## Local checks

Run formatting, linting, and tests before opening a pull request.

```bash
ruff check src tests
pytest
```

## Pull request checklist

- The feature is documented.
- The code has tests.
- The application starts locally.
- No secret values are committed.
