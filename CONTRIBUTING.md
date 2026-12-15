# Contributing

## Development workflow

1. Create a focused branch from `master`.
2. Keep changes small enough to review independently.
3. Add or update tests for behavior changes.
4. Update documentation when configuration, APIs, or developer workflows change.
5. Run the same validation used by CI before opening a pull request.

## Development dependencies

Install development tooling and application dependencies with:

```bash
python -m pip install -r requirements-dev.txt
```

## Required local checks

Run:

```bash
ruff check .
ruff format --check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Before committing Python changes, run the pinned Ruff formatter and verify both lint and formatting. Do not rely on CI as the first formatting check. For connector-only edits without a local runtime, explicitly report that validation is pending.

To apply Ruff formatting locally:

```bash
ruff format .
```

For container-related changes, also run:

```bash
cp .env.example .env
docker compose config --quiet
docker compose build
```

## Pull requests

Pull requests should:

- explain the problem being solved;
- summarize the implementation;
- call out migrations or configuration changes;
- include tests for fixes and new behavior;
- avoid unrelated refactors;
- keep generated IDE/editor files out of the repository.

Branches should be deleted after merge.
