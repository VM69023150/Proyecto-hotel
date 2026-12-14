from datetime import date, timedelta


def test_register_login_and_me_flow(client):
    register_payload = {
        "names": "María",
        "surname": "Paz",
        "document_type": "CC",
        "document_number": "3000000300",
        "email": "maria.paz@example.com",
        "password": "Password123*",
    }
    resp_reg = client.post("/auth/register", json=register_payload)
    assert resp_reg.status_code == 201
    user = resp_reg.json()
    assert user["email"] == "maria.paz@example.com"
    assert user["role"] == "guest"

    # Correo duplicado
    assert client.post("/auth/register", json=register_payload).status_code == 400

    # Contraseña incorrecta
    resp_bad = client.post(
        "/auth/login",
        data={"username": "maria.paz@example.com", "password": "wrong"},
    )
    assert resp_bad.status_code == 400

    # Login correcto
    resp_login = client.post(
        "/auth/login",
        data={"username": "maria.paz@example.com", "password": "Password123*"},
    )
    assert resp_login.status_code == 200
    token = resp_login.json()["access_token"]

    # Perfil autenticado
    resp_me = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert resp_me.status_code == 200
    assert resp_me.json()["email"] == "maria.paz@example.com"


def test_guest_booking_sync_with_admin_and_cancel(
    client, sample_rooms, guest_headers, admin_headers
):
    room = sample_rooms[0]  # disponible
    check_in = (date.today() + timedelta(days=5)).isoformat()
    check_out = (date.today() + timedelta(days=8)).isoformat()

    # Cliente reserva habitación
    resp_book = client.post(
        "/reservations/book",
        json={
            "room_id": room.id,
            "guest_phone": "3123456789",
            "check_in": check_in,
            "check_out": check_out,
            "guests_count": 2,
            "notes": "Llegada por la tarde",
        },
        headers=guest_headers,
    )
    assert resp_book.status_code == 201
    booked = resp_book.json()
    res_id = booked["id"]
    assert booked["status"] == "pendiente"
    assert float(booked["total_price"]) == float(room.price_per_night) * 3

    # Solapamiento en mismas fechas rechazado con 400
    resp_overlap = client.post(
        "/reservations/book",
        json={
            "room_id": room.id,
            "check_in": check_in,
            "check_out": check_out,
            "guests_count": 1,
        },
        headers=guest_headers,
    )
    assert resp_overlap.status_code == 400

    # Admin ve la reserva del cliente en el panel
    resp_admin_list = client.get("/reservations/", headers=admin_headers)
    assert resp_admin_list.status_code == 200
    assert any(r["id"] == res_id and r["status"] == "pendiente" for r in resp_admin_list.json())

    # Admin confirma la reserva
    resp_confirm = client.put(
        f"/reservations/{res_id}",
        json={"status": "confirmada"},
        headers=admin_headers,
    )
    assert resp_confirm.status_code == 200
    assert resp_confirm.json()["status"] == "confirmada"

    # Cliente ve su reserva confirmada en /reservations/me
    resp_me = client.get("/reservations/me", headers=guest_headers)
    assert resp_me.status_code == 200
    assert any(r["id"] == res_id and r["status"] == "confirmada" for r in resp_me.json())

    # Cliente cancela su reserva
    resp_cancel = client.post(
        f"/reservations/me/{res_id}/cancel",
        headers=guest_headers,
    )
    assert resp_cancel.status_code == 200
    assert resp_cancel.json()["status"] == "cancelada"

    # Admin ve la cancelación reflejada
    resp_admin_after = client.get("/reservations/", headers=admin_headers)
    assert any(r["id"] == res_id and r["status"] == "cancelada" for r in resp_admin_after.json())


def test_booking_validation_rules(client, sample_rooms, guest_headers):
    available_room = sample_rooms[0]
    occupied_room = sample_rooms[10]  # status='ocupada'
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    day_after = (date.today() + timedelta(days=2)).isoformat()

    # Fecha de entrada en el pasado
    resp_past = client.post(
        "/reservations/book",
        json={
            "room_id": available_room.id,
            "check_in": yesterday,
            "check_out": tomorrow,
            "guests_count": 1,
        },
        headers=guest_headers,
    )
    assert resp_past.status_code == 400

    # Fecha de salida igual o menor a entrada
    resp_dates = client.post(
        "/reservations/book",
        json={
            "room_id": available_room.id,
            "check_in": tomorrow,
            "check_out": tomorrow,
            "guests_count": 1,
        },
        headers=guest_headers,
    )
    assert resp_dates.status_code == 400

    # Exceder capacidad máxima
    resp_cap = client.post(
        "/reservations/book",
        json={
            "room_id": available_room.id,
            "check_in": tomorrow,
            "check_out": day_after,
            "guests_count": available_room.capacity + 5,
        },
        headers=guest_headers,
    )
    assert resp_cap.status_code == 400

    # Habitación ocupada / no disponible
    resp_occ = client.post(
        "/reservations/book",
        json={
            "room_id": occupied_room.id,
            "check_in": tomorrow,
            "check_out": day_after,
            "guests_count": 1,
        },
        headers=guest_headers,
    )
    assert resp_occ.status_code == 400


def test_admin_users_endpoint_access_control(client, admin_headers, guest_headers):
    # Sin token -> 401
    assert client.get("/users/").status_code == 401
    # Cliente -> 403
    assert client.get("/users/", headers=guest_headers).status_code == 403
    # Admin -> 200
    resp_ok = client.get("/users/", headers=admin_headers)
    assert resp_ok.status_code == 200
    assert len(resp_ok.json()) >= 2
