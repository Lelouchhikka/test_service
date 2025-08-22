import pytest
from fastapi.testclient import TestClient
from main import app
import database
import models
import crud

client = TestClient(app)

def setup_module(module):
    # Очистить БД перед тестами
    db = database.SessionLocal()
    db.query(models.Transaction).delete()
    db.query(models.User).delete()
    db.commit()
    db.close()

def test_create_user():
    response = client.post("/users", json={"name": "TestUser", "balance": 100})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "TestUser"
    assert data["balance"] == 100

def test_successful_transaction():
    # Создать двух пользователей
    u1 = client.post("/users", json={"name": "U1", "balance": 200}).json()
    u2 = client.post("/users", json={"name": "U2", "balance": 100}).json()
    # Перевод
    response = client.post("/transactions", json={"from_user_id": u1["id"], "to_user_id": u2["id"], "amount": 50})
    assert response.status_code == 200
    # Проверить балансы
    u1_new = client.get(f"/users/{u1['id']}").json()
    u2_new = client.get(f"/users/{u2['id']}").json()
    assert u1_new["balance"] == 150
    assert u2_new["balance"] == 150
    # Транзакция видна
    txs = client.get(f"/users/{u1['id']}/transactions?direction=out").json()
    assert any(tx["amount"] == 50 for tx in txs)

def test_insufficient_funds():
    u1 = client.post("/users", json={"name": "U3", "balance": 10}).json()
    u2 = client.post("/users", json={"name": "U4", "balance": 10}).json()
    response = client.post("/transactions", json={"from_user_id": u1["id"], "to_user_id": u2["id"], "amount": 100})
    assert response.status_code == 400
    assert "Insufficient funds" in response.text
    # Балансы не меняются
    u1_new = client.get(f"/users/{u1['id']}").json()
    assert u1_new["balance"] == 10

def test_llm_report():
    u1 = client.post("/users", json={"name": "LLMUser", "balance": 1000}).json()
    u2 = client.post("/users", json={"name": "LLMUser2", "balance": 1000}).json()
    client.post("/transactions", json={"from_user_id": u1["id"], "to_user_id": u2["id"], "amount": 100, "category": "test", "description": "desc"})
    response = client.get(f"/reports/summary?user_id={u1['id']}&period=last_30d")
    assert response.status_code == 200
    data = response.json()
    assert "summary" in data
    summary = data["summary"].lower()
    keywords = ["баланс", "категория", "операция", "поступления", "расходы"]
    assert any(k in summary for k in keywords)
