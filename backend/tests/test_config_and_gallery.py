from models.gallery_model import GalleryImage


def test_get_site_config_returns_200_with_defaults(client):
    response = client.get("/config")
    assert response.status_code == 200
    data = response.json()
    assert data["hotel_name"] == "ADSO Hotel"
    assert "Puerto Asís" in data["address"]
    assert "maps.google.com/maps" in data["google_maps_embed"]
    assert isinstance(data["social_networks"], list)
    assert isinstance(data["menu"], list)
    assert len(data["menu"]) >= 3


def test_update_site_config_social_networks_and_permissions(client, admin_headers, guest_headers):
    # Obtener configuración inicial
    initial = client.get("/config").json()
    payload = {
        "hotel_name": "Hotel Prueba Putumayo",
        "nit": "900123456-7",
        "address": "Barrio El Prado, Puerto Asís, Putumayo",
        "phone": "3101234567",
        "email": "contacto@hotelprueba.com",
        "logo_url": initial["logo_url"],
        "google_maps_embed": initial["google_maps_embed"],
        "facebook_url": "https://facebook.com/hotelprueba",
        "instagram_url": "https://instagram.com/hotelprueba",
        "check_in_time": "15:00",
        "check_out_time": "11:00",
        "social_networks": [
            {
                "name": "WhatsApp",
                "url": "https://wa.me/573101234567",
                "icon": "fa-brands fa-whatsapp",
            },
            {
                "name": "Facebook",
                "url": "https://facebook.com/hotelprueba",
                "icon": "fa-brands fa-facebook-f",
            },
        ],
        "menu": initial["menu"],
    }

    # Cliente no autorizado para editar configuración
    resp_forbidden = client.put("/config", json=payload, headers=guest_headers)
    assert resp_forbidden.status_code == 403

    # Admin actualiza correctamente
    resp_ok = client.put("/config", json=payload, headers=admin_headers)
    assert resp_ok.status_code == 200
    updated = resp_ok.json()
    assert updated["hotel_name"] == "Hotel Prueba Putumayo"
    assert updated["facebook_url"] == "https://facebook.com/hotelprueba"
    assert updated["instagram_url"] == "https://instagram.com/hotelprueba"
    assert len(updated["social_networks"]) == 2
    assert updated["social_networks"][0]["name"] == "WhatsApp"


def test_get_gallery_returns_200_with_images(client, db_session, admin_user):
    items = [
        GalleryImage(
            url="/static/images/gallery_lobby.jpg",
            title="Lobby Principal y Zona de Descanso",
            uploaded_by=admin_user.email,
        ),
        GalleryImage(
            url="/static/images/gallery_piscina_interior.jpg",
            title="Piscina Climatizada Interior",
            uploaded_by=admin_user.email,
        ),
        GalleryImage(
            url="/static/images/gallery_piscina_exterior.jpg",
            title="Piscina al Aire Libre y Solárium",
            uploaded_by=admin_user.email,
        ),
    ]
    db_session.add_all(items)
    db_session.commit()

    response = client.get("/gallery/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    titles = {img["title"] for img in data}
    assert "Lobby Principal y Zona de Descanso" in titles
    assert "Piscina Climatizada Interior" in titles
    assert "Piscina al Aire Libre y Solárium" in titles


def test_delete_nonexistent_gallery_image_returns_404(client, admin_headers):
    response = client.delete("/gallery/999999", headers=admin_headers)
    assert response.status_code == 404
