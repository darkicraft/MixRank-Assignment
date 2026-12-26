def test_get_sdks(client):
    response = client.get("/sdks")
    assert response.status_code == 200
    assert response.json() == {
        "sdks": [
            {"id": 1, "label": "Alpha"},
            {"id": 2, "label": "Beta"},
            {"id": 3, "label": "Gamma"},
        ]
    }


def test_get_sdks_filtered(client):
    response = client.get("/sdks", params=[("sdk", 2), ("sdk", 1)])
    assert response.status_code == 200
    assert response.json() == {
        "sdks": [
            {"id": 1, "label": "Alpha"},
            {"id": 2, "label": "Beta"},
        ]
    }


def test_get_sdks_rejects_unknown_sdk(client):
    response = client.get("/sdks", params=[("sdk", 1), ("sdk", 999)])
    assert response.status_code == 400
    assert response.json()["detail"] == "Unknown SDK id"


def test_get_sdks_deduplicates_sdk_ids(client):
    response = client.get("/sdks", params=[("sdk", 2), ("sdk", 2), ("sdk", 1)])
    assert response.status_code == 200
    assert response.json() == {
        "sdks": [
            {"id": 1, "label": "Alpha"},
            {"id": 2, "label": "Beta"},
        ]
    }


def test_get_matrix(client):
    response = client.get("/matrix", params=[("sdk", 1), ("sdk", 2)])
    assert response.status_code == 200
    assert response.json() == {
        "labels": ["Alpha", "Beta", "Not in selection"],
        "values": [3, 1, 2, 1, 3, 0, 2, 2, 2],
    }


def test_get_matrix_deduplicates_sdk_ids_and_keeps_order(client):
    response = client.get(
        "/matrix", params=[("sdk", 2), ("sdk", 1), ("sdk", 2)]
    )
    assert response.status_code == 200
    assert response.json()["labels"] == ["Beta", "Alpha", "Not in selection"]
    assert response.json()["values"] == [3, 1, 0, 1, 3, 2, 2, 2, 2]


def test_get_matrix_rejects_missing_sdk(client):
    response = client.get("/matrix")
    assert response.status_code == 422


def test_get_matrix_rejects_unknown_sdk(client):
    response = client.get("/matrix", params=[("sdk", 1), ("sdk", 999)])
    assert response.status_code == 400
    assert response.json()["detail"] == "Unknown SDK id"


def test_get_matrix_rejects_more_than_eight_distinct_sdks(client):
    params = [("sdk", sdk_id) for sdk_id in range(1, 10)]
    response = client.get("/matrix", params=params)
    assert response.status_code == 400
    assert response.json()["detail"] == "Max 8 SDKs allowed"


def test_get_matrix_counts_duplicates_once_for_limit(client):
    # Nine copies of the same id deduplicate to one valid selection.
    params = [("sdk", 1)] * 9
    response = client.get("/matrix", params=params)
    assert response.status_code == 200


def test_get_examples_switched(client):
    response = client.get(
        "/examples",
        params=[("sdk", 1), ("sdk", 2), ("from", 1), ("to", 2)],
    )
    assert response.status_code == 200
    assert response.json() == {"labels": ["App Twenty"]}


def test_get_examples_diagonal_sorted_by_rating(client):
    response = client.get(
        "/examples",
        params=[("sdk", 1), ("sdk", 2), ("from", 1), ("to", 1)],
    )
    assert response.status_code == 200
    assert response.json() == {
        "labels": ["App Seventy", "App Sixty", "App Ten"]
    }


def test_get_examples_from_outside_selection(client):
    response = client.get(
        "/examples", params=[("sdk", 1), ("sdk", 2), ("to", 1)]
    )
    assert response.status_code == 200
    assert response.json() == {"labels": ["App Seventy", "App Ten"]}


def test_get_examples_to_outside_selection(client):
    response = client.get(
        "/examples", params=[("sdk", 1), ("sdk", 2), ("from", 1)]
    )
    assert response.status_code == 200
    assert response.json() == {
        "labels": ["App Forty", "App Thirty"]
    }


def test_get_examples_empty_result(client):
    response = client.get(
        "/examples",
        params=[("sdk", 1), ("sdk", 2), ("from", 2)],
    )
    assert response.status_code == 200
    assert response.json() == {"labels": []}


def test_get_examples_outside_to_outside(client):
    response = client.get("/examples", params=[("sdk", 1), ("sdk", 2)])
    assert response.status_code == 200
    assert response.json() == {"labels": ["App Ninety", "App Eighty"]}


def test_get_examples_validates_from_and_to_are_selected(client):
    response = client.get(
        "/examples", params=[("sdk", 1), ("sdk", 2), ("from", 3)]
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "'from' must be in 'sdk'"

    response = client.get(
        "/examples",
        params=[("sdk", 1), ("sdk", 2), ("to", 3)],
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "'to' must be in 'sdk'"


def test_get_examples_validates_sdk_selection(client):
    response = client.get(
        "/examples",
        params=[("sdk", 1), ("sdk", 999), ("from", 1)],
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Unknown SDK id"


def test_get_examples_requires_sdk(client):
    response = client.get("/examples", params=[("from", 1)])
    assert response.status_code == 422
