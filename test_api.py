import io

import pytest

from app import create_app, db
from catalogo import carregar_catalogo_no_banco
from models.database import AvistamentoImg, Passaro, Usuario


@pytest.fixture()
def client():
    test_app = create_app()
    test_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
    )

    with test_app.app_context():
        db.create_all()
        yield test_app.test_client()
        db.session.remove()
        db.drop_all()


def test_versioned_api_health_and_empty_catalog(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json["status"] == "ok"
    assert health.json["banco"] == "ok"

    catalog = client.get("/api/v1/aves")
    assert catalog.status_code == 200
    assert catalog.json["dados"] == []
    assert catalog.json["paginacao"]["total"] == 0

    sightings = client.get("/api/v1/avistamentos")
    assert sightings.status_code == 200
    assert sightings.json["dados"] == []


def test_versioned_api_returns_species_details(client):
    with client.application.app_context():
        bird = Passaro(
            nome_popular="Araponga",
            nome_binomial="Procnias nudicollis",
            passaro_familia="Cotingidae",
            estado_conservacao="NT",
            passaro_descricao="Ave conhecida pelo canto metálico.",
            envergadura_cm=50,
        )
        db.session.add(bird)
        db.session.commit()
        bird_id = bird.passaro_id

    response = client.get(f"/api/v1/aves/{bird_id}")
    assert response.status_code == 200
    assert response.json["nome_popular"] == "Araponga"
    assert response.json["nome_cientifico"] == "Procnias nudicollis"


def test_catalog_seed_is_idempotent_and_keeps_unknown_wingspan_null(client):
    with client.application.app_context():
        primeira_carga = carregar_catalogo_no_banco()
        segunda_carga = carregar_catalogo_no_banco()
        assert primeira_carga == {
            "especies_inseridas": 12,
            "imagens_inseridas": 2,
        }
        assert segunda_carga == {
            "especies_inseridas": 0,
            "imagens_inseridas": 0,
        }
        assert Passaro.query.count() == 12
        maria = db.session.scalar(
            db.select(Passaro).where(
                Passaro.nome_binomial == "Onychorhynchus swainsoni"
            )
        )
        maria_id = maria.passaro_id
        assert maria.envergadura_cm == 0

    catalog = client.get("/api/v1/aves?per_page=20")
    assert catalog.status_code == 200
    assert catalog.json["paginacao"]["total"] == 12
    maria_api = next(
        item
        for item in catalog.json["dados"]
        if item["nome_cientifico"] == "Onychorhynchus swainsoni"
    )
    assert maria_api["envergadura_cm"] is None
    assert maria_api["imagem_principal"].startswith("https://upload.wikimedia.org/")
    detalhes = client.get(f"/aves/{maria_id}")
    assert detalhes.status_code == 200
    html = detalhes.get_data(as_text=True)
    assert "Não informada" in html
    assert "Fontes consultadas" in html
    assert "Crédito e licença" in html

    lista = client.get("/aves")
    assert lista.status_code == 200
    html_lista = lista.get_data(as_text=True)
    assert "Crédito da foto" in html_lista
    assert "tie_sangue.png" not in html_lista


def test_species_form_accepts_unknown_wingspan(client):
    response = client.post(
        "/cadastro-aves",
        data={
            "nome_popular": "Ave de teste",
            "nome_binomial": "Avis testis",
            "passaro_familia": "Testidae",
            "estado_conservacao": "LC",
            "passaro_descricao": "Registro usado somente no teste.",
            "envergadura_cm": "",
        },
    )
    assert response.status_code == 302
    assert "/aves/" in response.headers["Location"]


def test_avistamento_rejects_latitude_outside_valid_range(client):
    with client.application.app_context():
        bird = Passaro(
            nome_popular="Araponga",
            nome_binomial="Procnias nudicollis",
            passaro_familia="Cotingidae",
            estado_conservacao="NT",
            passaro_descricao="Ave conhecida pelo canto metálico.",
            envergadura_cm=50,
        )
        user = Usuario(
            usuario_nome="Pessoa de teste",
            usuario_login="teste",
            usuario_email="teste@example.com",
            senha_hash="hash-de-teste",
        )
        db.session.add_all([bird, user])
        db.session.commit()
        bird_id = bird.passaro_id
        user_id = user.usuario_id

    with client.session_transaction() as session_data:
        session_data["usuario_id"] = user_id

    response = client.post(
        "/avistamentos",
        data={
            "passaro_id": str(bird_id),
            "latitude": "91",
            "longitude": "-69",
            "imagem": (io.BytesIO(b"dados de imagem"), "foto.jpg"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/avistamentos")
    with client.application.app_context():
        assert AvistamentoImg.query.count() == 0
