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
    matrix = [0] * (matrix_n * matrix_n)
    for app in apps.values():
        for id in app["has"]:
            i = sdk_index[id]
            j = sdk_index[id]
            matrix[i * matrix_n + j] = matrix[i * matrix_n + j] + 1

        if len(app["had"]) > 0 and len(app["has"]) > 0:
            for id_had in app["had"]:
                for id_has in app["has"]:
                    i = sdk_index[id_had]
                    j = sdk_index[id_has]
                    matrix[i * matrix_n + j] = matrix[i * matrix_n + j] + 1

        if len(app["had"]) > 0 and len(app["has"]) == 0:
            for id_had in app["had"]:
                i = sdk_index[id_had]
                j = matrix_n - 1
                matrix[i * matrix_n + j] = matrix[i * matrix_n + j] + 1

        if len(app["had"]) == 0 and len(app["has"]) > 0:
            for id_has in app["has"]:
                i = matrix_n - 1
                j = sdk_index[id_has]
                matrix[i * matrix_n + j] = matrix[i * matrix_n + j] + 1

    with closing(open_db()) as conn:
        matrix[-1] = conn.execute("SELECT COUNT(*) FROM app").fetchone()[0] - len(apps)

    return matrix


def get_examples(sdk_ids: list[int], from_id: int | None, to_id: int | None):
    if from_id is None and to_id is None:
        # Apps that have no relationship to any selected SDK.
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
        return [app_id for app_id, in rows]

    matches = []
    for app_id, app in _group_apps(sdk_ids).items():
        had = app["had"]
        has = app["has"]

        if from_id == to_id:  # diagonal
            match = to_id in has
        elif from_id is None:  # not removed
            match = not had and to_id in has
        elif to_id is None:  # removed, has nothing
            match = from_id in had and not has
        else:  # switched
            match = from_id in had and to_id in has

        if match:
            matches.append(app_id)

    return matches
