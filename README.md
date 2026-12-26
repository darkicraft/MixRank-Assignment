# MixRank Assignment

## Running the app
```
pip install -r requirements.txt
pytest
fastapi dev main.py
```
Optionally, use Nix:
```
nix-shell
pytest
fastapi dev main.py
```

- Main app: `http://127.0.0.1:8000`.
- Swagger Docs: `http://127.0.0.1:8000/docs`.
- Tests use an isolated temporary SQLite database and do not modify `data.db`.

## Future Optimizations

- Add an index to `app_sdk` table.
- Paginate the `/examples` endpoint.
- Memoize (cache) service functions.
- Move `matrix` aggregation into SQLite.

## AI disclosure

The following files are completely or partially AI-generated:
- `frontend/index.html` -> assignment is backend focused; a minimal frontend is made.
- `tests/conftest.py` -> boilerplate harness for other tests.
- `default.nix` -> not experienced with Nix.

Additionally, AI has been used to code review, but not generate any further code.
