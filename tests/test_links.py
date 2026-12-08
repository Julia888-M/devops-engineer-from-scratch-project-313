import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from database import get_session
from main import app


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_crud_and_redirect(client: TestClient):
    # 1. Создание (201)
    res = client.post(
        "/api/links",
        json={"original_url": "https://example.com/long-url", "short_name": "exmpl"},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["id"] == 1
    assert data["short_name"] == "exmpl"
    assert data["short_url"].endswith("/r/exmpl")

    # 2. Конфликт уникального short_name (409)
    dup = client.post(
        "/api/links",
        json={"original_url": "https://example.com", "short_name": "exmpl"},
    )
    assert dup.status_code == 409
    assert "detail" in dup.json()

    # 3. Список (200)
    list_res = client.get("/api/links")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    # 4. Получение по ID (200)
    get_res = client.get("/api/links/1")
    assert get_res.status_code == 200
    assert get_res.json()["original_url"] == "https://example.com/long-url"

    # 5. Редирект (302)
    redir = client.get("/r/exmpl", follow_redirects=False)
    assert redir.status_code == 302
    assert redir.headers["location"] == "https://example.com/long-url"

    # 6. Обновление (200)
    upd = client.put(
        "/api/links/1",
        json={"original_url": "https://example.com", "short_name": "exmpl2"},
    )
    assert upd.status_code == 200
    assert upd.json()["short_name"] == "exmpl2"

    # 7. Удаление (204)
    dele = client.delete("/api/links/1")
    assert dele.status_code == 204
    assert client.get("/api/links/1").status_code == 404


def test_errors(client: TestClient):
    # Невалидный URL -> 422
    bad = client.post(
        "/api/links",
        json={"original_url": "not-a-url", "short_name": "bad"},
    )
    assert bad.status_code == 422
    assert "detail" in bad.json()

    # Несуществующие записи -> 404
    assert client.get("/api/links/999").status_code == 404
    assert client.delete("/api/links/999").status_code == 404
    assert client.get("/r/unknown", follow_redirects=False).status_code == 404


def test_pagination(client: TestClient):
    for i in range(1, 13):
        res = client.post(
            "/api/links",
            json={
                "original_url": f"https://example.com/{i}",
                "short_name": f"link-{i}",
            },
        )
        assert res.status_code == 201

    # Первые 10 записей: range=[0,10]
    res1 = client.get("/api/links?range=[0,10]")
    assert res1.status_code == 200
    assert res1.headers["content-range"] == "links 0-10/12"
    data1 = res1.json()
    assert len(data1) == 10
    assert data1[0]["short_name"] == "link-1"
    assert data1[-1]["short_name"] == "link-10"

    # Пропуск 5 записей, получение следующих 5: range=[5, 10]
    res2 = client.get("/api/links?range=[5, 10]")
    assert res2.status_code == 200
    assert res2.headers["content-range"] == "links 5-10/12"
    data2 = res2.json()
    assert len(data2) == 5
    assert data2[0]["short_name"] == "link-6"
    assert data2[-1]["short_name"] == "link-10"

    # Хвост списка за пределами total: range=[10, 20]
    res3 = client.get("/api/links?range=[10, 20]")
    assert res3.status_code == 200
    assert res3.headers["content-range"] == "links 10-12/12"
    assert len(res3.json()) == 2

    # Невалидный параметр range -> 422
    bad_range = client.get("/api/links?range=invalid")
    assert bad_range.status_code == 422
