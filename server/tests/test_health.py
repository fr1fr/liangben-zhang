from fastapi.testclient import TestClient

from app.main import create_app


def _client(tmp_path) -> TestClient:
    database = (tmp_path / "test.db").as_posix()
    app = create_app(f"sqlite:///{database}")
    return TestClient(app)


def test_health(tmp_path) -> None:
    response = _client(tmp_path).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_and_reject_wrong_password(tmp_path) -> None:
    client = _client(tmp_path)
    created = client.post("/register", json={"email": "a@b.com", "password": "secret12"})
    assert created.status_code == 200
    wrong = client.post("/login", json={"email": "a@b.com", "password": "nope1234"})
    assert wrong.status_code == 401
    ok = client.post("/login", json={"email": "a@b.com", "password": "secret12"})
    assert ok.status_code == 200


def test_transfer_is_not_monthly_expense(tmp_path) -> None:
    client = _client(tmp_path)
    token = client.post("/register", json={"email": "a@b.com", "password": "secret12"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    ledger_id = client.get("/ledgers", headers=headers).json()[0]["id"]
    accounts = client.get("/accounts", params={"ledger_id": ledger_id}, headers=headers).json()
    categories = client.get("/categories", params={"ledger_id": ledger_id}, headers=headers).json()
    cash = next(item for item in accounts if item["name"] == "现金")
    wechat = next(item for item in accounts if item["name"] == "微信")
    food = next(item for item in categories if item["name"] == "餐饮")
    meal = client.post(
        "/transactions",
        headers=headers,
        json={
            "ledger_id": ledger_id,
            "type": "expense",
            "amount_cents": 3200,
            "account_id": wechat["id"],
            "category_id": food["id"],
            "occurred_at": "2026-11-28T08:00:00",
        },
    )
    assert meal.status_code == 200
    moved = client.post(
        "/transactions",
        headers=headers,
        json={
            "ledger_id": ledger_id,
            "type": "transfer",
            "amount_cents": 100000,
            "account_id": cash["id"],
            "to_account_id": wechat["id"],
            "occurred_at": "2026-11-28T09:00:00",
        },
    )
    assert moved.status_code == 200
    summary = client.get("/summary", params={"ledger_id": ledger_id, "month": "2026-11"}, headers=headers).json()
    assert summary["expense_cents"] == 3200
    assert summary["income_cents"] == 0
    other = TestClient(client.app)
    other_token = other.post("/register", json={"email": "c@d.com", "password": "secret12"}).json()["access_token"]
    hidden = other.get("/ledgers", headers={"Authorization": f"Bearer {other_token}"}).json()
    assert hidden[0]["id"] != ledger_id
