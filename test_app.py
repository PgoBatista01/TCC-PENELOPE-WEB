from app import app, db


def test_app_starts_and_routes_load():
    app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:")
    with app.app_context():
        db.drop_all()
        db.create_all()

    client = app.test_client()
    for path in "/", "/aves", "/cadastro-aves", "/avistamentos", "/login", "/estatisticas", "/mapa", "/sobre", "/validacao":
        response = client.get(path)
        assert response.status_code == 200, (path, response.status_code)
