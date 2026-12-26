from contextlib import closing

from backend.db import open_db


def _group_apps(sdk_ids: list[int]):
    # [(app_id, sdk_id, installed), ...]
    query = "SELECT app_id, sdk_id, installed FROM app_sdk"
    params = []
    marks = ",".join("?" * len(sdk_ids))
    query += f" WHERE sdk_id IN ({marks})"
    params = sdk_ids

    tuples = []
    with closing(open_db()) as conn:
        tuples = conn.execute(query, params).fetchall()

    apps = {}
    for app_id, sdk_id, installed in tuples:
        if app_id not in apps:
            apps[app_id] = {"has": set(), "had": set()}

        if installed:
            apps[app_id]["has"].add(sdk_id)
        else:
            apps[app_id]["had"].add(sdk_id)

    return apps


def get_sdks(sdk_ids: list[int] | None = None):
    # [(id, name), ...]
    if sdk_ids is not None and not sdk_ids:
        return []

    query = "SELECT id, name FROM sdk"
    params = []
    if sdk_ids is not None:
        marks = ",".join("?" * len(sdk_ids))
        query += f" WHERE id IN ({marks})"
        params = sdk_ids

    with closing(open_db()) as conn:
        return conn.execute(query, params).fetchall()


def get_apps(app_ids: list[int] | None = None):
    # [(id, name), ...]
    if app_ids is not None and not app_ids:
        return []

    query = "SELECT id, name FROM app"
    params = []
    if app_ids is not None:
        marks = ",".join("?" * len(app_ids))
        query += f" WHERE id IN ({marks})"
        params = app_ids
    query += " ORDER BY five_star_ratings DESC"

    with closing(open_db()) as conn:
        return conn.execute(query, params).fetchall()


def get_matrix(sdk_ids: list[int]):
    apps = _group_apps(sdk_ids)

    sdk_index = {sdk_id: i for i, sdk_id in enumerate(sdk_ids)}
    matrix_n = len(sdk_ids) + 1
    outside = matrix_n - 1
    matrix = [0] * (matrix_n * matrix_n)

    def add(from_sdk: int | None, to_sdk: int | None):
        row = outside if from_sdk is None else sdk_index[from_sdk]
        col = outside if to_sdk is None else sdk_index[to_sdk]
        matrix[row * matrix_n + col] += 1

    for app in apps.values():
        has = app["has"]
        had = app["had"]

        # 1. A -> A: diagonal, currently has this SDK
        for sdk_id in has:
            add(sdk_id, sdk_id)

        # 2. A -> B: switched, had selected SDKs and now has selected SDKs
        if had and has:
            for from_id in had:
                for to_id in has:
                    add(from_id, to_id)

        # 3. A -> outside: had selected SDKs, currently has none
        if had and not has:
            for from_id in had:
                add(from_id, None)

        # 4. outside -> B: currently has selected SDKs, previously had none
        if has and not had:
            for to_id in has:
                add(None, to_id)

    # 5. outside -> outside: no rows for any selected SDK
    with closing(open_db()) as conn:
        total_apps = conn.execute("SELECT COUNT(*) FROM app").fetchone()[0]
    matrix[outside * matrix_n + outside] = total_apps - len(apps)

    return matrix


def get_examples(sdk_ids: list[int], from_id: int | None, to_id: int | None):
    matches = []
    is_outside_outside = from_id is None and to_id is None

    if not is_outside_outside:
        for app_id, app in _group_apps(sdk_ids).items():
            has = app["has"]
            had = app["had"]

            if from_id == to_id:
                # 1. A -> A: diagonal, currently has this SDK
                match = to_id in has
            elif from_id is not None and to_id is not None:
                # 2. A -> B: switched, had selected SDKs and now has selected SDKs
                match = from_id in had and to_id in has
            elif to_id is None:
                # 3. A -> outside: had selected SDKs, currently has none
                match = from_id in had and not has
            else:
                # 4. outside -> B: currently has selected SDKs, previously had none
                match = not had and to_id in has

            if match:
                matches.append(app_id)

    # 5. outside -> outside: no rows for any selected SDK
    if is_outside_outside:
        with closing(open_db()) as conn:
            if not sdk_ids:
                rows = conn.execute("SELECT id FROM app").fetchall()
            else:
                marks = ",".join("?" * len(sdk_ids))
                rows = conn.execute(
                    "SELECT id FROM app WHERE id NOT IN "
                    f"(SELECT app_id FROM app_sdk WHERE sdk_id IN ({marks}))",
                    sdk_ids,
                ).fetchall()
        matches = [app_id for app_id, in rows]

    return matches
