def test_list_rooms_returns_200_and_all_rooms(client, sample_rooms):
    response = client.get("/rooms/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 12
    assert data[0]["room_number"] == "101"
    assert data[-1]["room_number"] == "112"


def test_list_rooms_pagination_limit_5_and_10(client, sample_rooms):
    resp_5 = client.get("/rooms/", params={"skip": 0, "limit": 5})
    assert resp_5.status_code == 200
    page1_5 = resp_5.json()
    assert len(page1_5) == 5

    resp_5_page2 = client.get("/rooms/", params={"skip": 5, "limit": 5})
    assert resp_5_page2.status_code == 200
    page2_5 = resp_5_page2.json()
    assert len(page2_5) == 5
    assert page1_5[0]["id"] != page2_5[0]["id"]

    resp_10 = client.get("/rooms/", params={"skip": 0, "limit": 10})
    assert resp_10.status_code == 200
    assert len(resp_10.json()) == 10

    resp_10_page2 = client.get("/rooms/", params={"skip": 10, "limit": 10})
    assert resp_10_page2.status_code == 200
    assert len(resp_10_page2.json()) == 2


def test_list_rooms_filters_by_status_and_type(client, sample_rooms):
    resp_disp = client.get("/rooms/", params={"status_filter": "disponible"})
    assert resp_disp.status_code == 200
    assert len(resp_disp.json()) == 10
    assert all(r["status"] == "disponible" for r in resp_disp.json())

    resp_suite = client.get("/rooms/", params={"type_filter": "Suite"})
    assert resp_suite.status_code == 200
    assert len(resp_suite.json()) >= 2
    assert all("suite" in r["type"].lower() for r in resp_suite.json())


def test_get_room_detail_existing_returns_200(client, sample_rooms):
    target = sample_rooms[0]
    response = client.get(f"/rooms/{target.id}")
    assert response.status_code == 200
    room = response.json()
    assert room["id"] == target.id
    assert room["room_number"] == target.room_number
    assert room["type"] == target.type
    assert float(room["price_per_night"]) == float(target.price_per_night)
    assert room["capacity"] == target.capacity
    assert isinstance(room["amenities"], list)
    assert room["status"] == "disponible"


def test_get_room_detail_nonexistent_returns_404(client):
    response = client.get("/rooms/999999")
    assert response.status_code == 404


def test_admin_room_crud_and_guest_forbidden(client, admin_headers, guest_headers):
    payload = {
        "room_number": "401",
        "type": "Suite",
        "description": "Suite de prueba CRUD",
        "price_per_night": 450000,
        "capacity": 3,
        "amenities": ["Wi-Fi gratis", "Jacuzzi"],
        "status": "disponible",
        "images": [],
    }

    # Un cliente normal no puede crear habitaciones
    resp_forbidden = client.post("/rooms/", json=payload, headers=guest_headers)
    assert resp_forbidden.status_code == 403

    # Admin crea habitación
    resp_create = client.post("/rooms/", json=payload, headers=admin_headers)
    assert resp_create.status_code == 201
    created = resp_create.json()
    room_id = created["id"]
    assert created["room_number"] == "401"

    # Número duplicado devuelve 400
    resp_dup = client.post("/rooms/", json=payload, headers=admin_headers)
    assert resp_dup.status_code == 400

    # Admin cambia estado
    resp_upd = client.put(f"/rooms/{room_id}", json={"status": "mantenimiento"}, headers=admin_headers)
    assert resp_upd.status_code == 200
    assert resp_upd.json()["status"] == "mantenimiento"

    # Admin elimina habitación
    resp_del = client.delete(f"/rooms/{room_id}", headers=admin_headers)
    assert resp_del.status_code == 200

    # Verificar que ya no existe
    assert client.get(f"/rooms/{room_id}").status_code == 404
