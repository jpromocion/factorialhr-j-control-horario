from unittest.mock import MagicMock, call

from factorialhr_j.factorialhr.service import API_VERSION, FactorialService
from factorialhr_j.models import Shift


SHIFT_ID = "900719925474099312345"
EMPLOYEE_ID = "900719925474099312346"


def shift_response():
    return {
        "id": SHIFT_ID,
        "employee_id": EMPLOYEE_ID,
        "date": "2026-06-02",
        "clock_in": "2026-06-02T08:00:00",
        "clock_out": "2026-06-02T15:00:00",
        "workable": True,
        "minutes": 420,
    }


def test_get_methods_use_versioned_routes_and_string_employee_ids():
    service = FactorialService()
    service.client = MagicMock()
    service.client.get.return_value = {"data": []}

    service.get_estimated_times("2026-06-01", "2026-06-02", EMPLOYEE_ID)
    service.get_worked_times("2026-06-01", "2026-06-02", EMPLOYEE_ID)
    service.get_shifts("2026-06-01", "2026-06-02", EMPLOYEE_ID)

    base_path = f"/api/{API_VERSION}/resources/attendance"
    assert API_VERSION == "2026-07-01"
    assert service.client.get.call_args_list == [
        call(
            f"{base_path}/estimated_times",
            {"employee_ids[]": EMPLOYEE_ID, "start_on": "2026-06-01", "end_on": "2026-06-02"},
        ),
        call(
            f"{base_path}/worked_times",
            {
                "employee_ids[]": EMPLOYEE_ID,
                "start_on": "2026-06-01",
                "end_on": "2026-06-02",
                "include_time_range_category": "true",
                "include_non_attendable_employees": "true",
            },
        ),
        call(
            f"{base_path}/shifts",
            {"employee_ids[]": EMPLOYEE_ID, "start_on": "2026-06-01", "end_on": "2026-06-02"},
        ),
    ]


def test_calendar_route_remains_unversioned_and_passes_employee_id():
    service = FactorialService()
    service.client = MagicMock()
    service.client.get.return_value = []

    service.get_calendar("2026-06-01", "2026-06-02", EMPLOYEE_ID)

    service.client.get.assert_called_once_with(
        "/attendance/calendar",
        {"start_on": "2026-06-01", "end_on": "2026-06-02", "id": EMPLOYEE_ID},
    )


def test_create_update_and_delete_preserve_string_ids():
    service = FactorialService()
    service.client = MagicMock()
    service.client.post.return_value = shift_response()
    service.client.put.return_value = shift_response()
    service.client.delete.return_value = shift_response()
    path = f"/api/{API_VERSION}/resources/attendance/shifts"

    created = service.create_shift(
        EMPLOYEE_ID,
        "2026-06-02",
        "2026-06-02T08:00:00",
        "2026-06-02T15:00:00",
    )
    updated = service.update_shift(SHIFT_ID, "2026-06-02T09:00:00", "2026-06-02T16:00:00")
    deleted = service.delete_shift(SHIFT_ID)

    service.client.post.assert_called_once_with(
        path,
        {
            "employee_id": EMPLOYEE_ID,
            "date": "2026-06-02",
            "clock_in": "2026-06-02T08:00:00",
            "clock_out": "2026-06-02T15:00:00",
        },
    )
    service.client.put.assert_called_once_with(
        f"{path}/{SHIFT_ID}",
        {"id": SHIFT_ID, "clock_in": "2026-06-02T09:00:00", "clock_out": "2026-06-02T16:00:00"},
    )
    service.client.delete.assert_called_once_with(f"{path}/{SHIFT_ID}")
    assert created == updated == deleted == Shift.from_api(shift_response())
    assert created.id == SHIFT_ID
    assert created.employee_id == EMPLOYEE_ID


def test_shift_from_api_keeps_large_string_identifiers_unchanged():
    shift = Shift.from_api(shift_response())

    assert shift.id == SHIFT_ID
    assert shift.employee_id == EMPLOYEE_ID
