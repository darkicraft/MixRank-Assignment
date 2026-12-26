from backend import service


def test_get_sdks_returns_all_and_filters(test_db):
    assert service.get_sdks() == [(1, "Alpha"), (2, "Beta"), (3, "Gamma")]
    assert service.get_sdks([3, 1]) == [(1, "Alpha"), (3, "Gamma")]
    assert service.get_sdks([999]) == []
    assert service.get_sdks([]) == []


def test_get_apps_orders_by_ratings_descending(test_db):
    all_apps = service.get_apps()
    assert [app_id for app_id, _ in all_apps] == [
        90,
        80,
        70,
        60,
        50,
        40,
        30,
        20,
        10,
    ]

    subset = service.get_apps([70, 10, 40])
    assert [app_id for app_id, _ in subset] == [70, 40, 10]
    assert [name for _, name in subset] == [
        "App Seventy",
        "App Forty",
        "App Ten",
    ]

    assert service.get_apps([]) == []


def test_get_matrix_for_multiple_sdks(test_db):
    # Rows/columns: Alpha, Beta, Not in selection.
    assert service.get_matrix([1, 2]) == [
        3,
        1,
        2,
        1,
        3,
        0,
        2,
        2,
        2,
    ]


def test_get_matrix_for_single_sdk_counts_outside_apps(test_db):
    # Rows/columns: Alpha, Not in selection.
    # App 50 (Beta only) and apps 80/90 are outside the selection.
    # App 60 has Alpha and had Beta, which is outside this selection.
    assert service.get_matrix([1]) == [3, 3, 3, 3]


def test_get_matrix_for_sdk_with_no_apps(test_db):
    # No app uses SDK 999, so all 9 apps are outside the selection.
    assert service.get_matrix([999]) == [0, 0, 0, 9]


def test_get_examples_switched_sdks(test_db):
    assert service.get_examples([1, 2], 1, 2) == [20]
    assert service.get_examples([1, 2], 2, 1) == [60]


def test_get_examples_diagonal_returns_current_users(test_db):
    assert set(service.get_examples([1, 2], 1, 1)) == {10, 60, 70}
    assert set(service.get_examples([1, 2], 2, 2)) == {20, 50, 70}


def test_get_examples_from_outside_selection(test_db):
    # Apps that have the SDK and never had any selected SDK.
    assert set(service.get_examples([1, 2], None, 1)) == {10, 70}
    assert set(service.get_examples([1, 2], None, 2)) == {50, 70}


def test_get_examples_to_outside_selection(test_db):
    # Apps that had the SDK and no longer have any selected SDK.
    assert set(service.get_examples([1, 2], 1, None)) == {30, 40}
    assert set(service.get_examples([1, 2], 2, None)) == set()


def test_get_examples_outside_to_outside(test_db):
    assert set(service.get_examples([1, 2], None, None)) == {80, 90}
    assert set(service.get_examples([1], None, None)) == {50, 80, 90}


def test_get_examples_ignores_unselected_sdk_rows(test_db):
    assert set(service.get_examples([1], 1, 1)) == {10, 60, 70}
    assert set(service.get_examples([1], 1, None)) == {20, 30, 40}
    assert set(service.get_examples([1], None, 1)) == {10, 60, 70}
