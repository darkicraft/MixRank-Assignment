# MixRank Assignment

## Running the app

With Python:

```bash
pip install -r requirements.txt
fastapi dev main.py
```

With Nix:

```bash
nix-shell
fastapi dev main.py
```

- Main app: `http://127.0.0.1:8000`
- Swagger Docs: `http://127.0.0.1:8000/docs`
- The frontend is served at `/`.

## Running tests

```bash
pytest
```

Tests use an isolated temporary SQLite database and do not modify `data.db`.

## Future Optimizations

- Add an index to `app_sdk` table.
- Memoize (cache) service functions.
- Move aggregation and filtering logic into SQLite.
- Paginate the `/examples` endpoint.

## AI disclosure

The following files are completely or partially AI-generated:
- `frontend/index.html` -> assignment is backend focused; a minimal frontend is made.
- `tests/conftest.py` -> boilerplate harness for other tests.
- `default.nix` -> not experienced with Nix.

Additionally, AI has been used to code review, but not generate any further code.
