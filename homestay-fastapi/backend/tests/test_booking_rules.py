from datetime import datetime, timedelta, timezone

import pytest

from tests.conftest import register_and_login


@pytest.fixture
def place(client, auth_headers):
    return client.post("/api/places", headers=auth_headers, json={
        "title": "Loft", "address": "Gangtok", "price": 100.0, "max_guests": 2,
    }).json()


def _book(client, headers, place, check_in="2099-07-01", check_out="2099-07-04", guests=1):
    return client.post("/api/bookings", headers=headers, json={
        "place_id": place["id"], "guests": guests,
        "check_in": f"{check_in}T00:00:00Z", "check_out": f"{check_out}T00:00:00Z",
    })


def _pay(client, headers, booking_id):
    intent = client.post("/api/payments/create-intent", headers=headers,
                         json={"booking_id": booking_id}).json()
    client.post("/api/payments/confirm", headers=headers,
                json={"payment_id": intent["payment_id"]})
    return intent


@pytest.mark.parametrize("check_out", ["2099-07-01", "2099-06-28"])
def test_check_out_must_be_after_check_in(client, auth_headers, place, check_out):
    assert _book(client, auth_headers, place, check_out=check_out).status_code == 422


@pytest.mark.parametrize("guests", [0, 3])
def test_guest_count_must_fit_the_place(client, auth_headers, place, guests):
    assert _book(client, auth_headers, place, guests=guests).status_code == 422


def test_paid_dates_cannot_be_booked_again(client, auth_headers, place):
    _pay(client, auth_headers, _book(client, auth_headers, place).json()["id"])
    other = register_and_login(client, name="Bob", email="bob@example.com")
    assert _book(client, other, place, "2099-07-03", "2099-07-06").status_code == 409
    # Checking in on the day the previous guest checks out is fine.
    assert _book(client, other, place, "2099-07-04", "2099-07-06").status_code == 201


def test_second_payment_for_overlapping_dates_is_refused(client, auth_headers, place):
    # Two unpaid requests may overlap; only the first one to pay gets the dates.
    other = register_and_login(client, name="Bob", email="bob@example.com")
    first = _book(client, auth_headers, place).json()
    second = _book(client, other, place).json()
    intent = client.post("/api/payments/create-intent", headers=other,
                         json={"booking_id": second["id"]}).json()
    _pay(client, auth_headers, first["id"])
    res = client.post("/api/payments/confirm", headers=other,
                      json={"payment_id": intent["payment_id"]})
    assert res.status_code == 409


def test_paid_booking_cannot_be_paid_again(client, auth_headers, place):
    booking_id = _book(client, auth_headers, place).json()["id"]
    intent = _pay(client, auth_headers, booking_id)
    again = client.post("/api/payments/create-intent", headers=auth_headers,
                        json={"booking_id": booking_id})
    assert again.status_code == 409
    again = client.post("/api/payments/confirm", headers=auth_headers,
                        json={"payment_id": intent["payment_id"]})
    assert again.status_code == 409


def test_cannot_pay_for_someone_elses_booking(client, auth_headers, place):
    booking_id = _book(client, auth_headers, place).json()["id"]
    other = register_and_login(client, name="Bob", email="bob@example.com")
    res = client.post("/api/payments/create-intent", headers=other,
                      json={"booking_id": booking_id})
    assert res.status_code == 403


@pytest.mark.parametrize("field,value", [("price", -5), ("price", 0), ("max_guests", 0)])
def test_listing_numbers_must_be_positive(client, auth_headers, field, value):
    body = {"title": "Loft", "address": "Gangtok", "price": 10, "max_guests": 1, field: value}
    assert client.post("/api/places", headers=auth_headers, json=body).status_code == 422


def test_past_dates_cannot_be_booked(client, auth_headers, place):
    assert _book(client, auth_headers, place, "2020-01-01", "2020-01-03").status_code == 422


def test_yesterday_is_allowed_for_visitors_behind_utc(client, auth_headers, place):
    # "Today" in the Americas can still be "yesterday" in UTC.
    start = datetime.now(timezone.utc).date() - timedelta(days=1)
    res = _book(client, auth_headers, place, str(start), str(start + timedelta(days=3)))
    assert res.status_code == 201
