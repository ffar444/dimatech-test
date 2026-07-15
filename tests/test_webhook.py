import hashlib
import os

from src.routes.webhook_routes import WEBHOOK_SECRET_KEY

async def test_webhook_payment_success(app, db_session):
    correct_unencrypted_signature = (str(1) # account_id
                         + str(500) # amount
                         + str(0) # transaction_id
                         + str(1) # user_id
                         + WEBHOOK_SECRET_KEY)
    encoded_signature = hashlib.sha256(correct_unencrypted_signature.encode()).hexdigest()
    simulated_request = {
        "transaction_id": "0",
        "account_id": 1,
        "user_id": 1,
        "amount": 500,
        "signature": encoded_signature
    }
    _, response = await app.asgi_client.post(
        '/webhooks/payment', json=simulated_request
    )
    assert response.status_code == 200
    assert response.json['payment_id']


async def test_webhook_payment_no_such_account_success(app, db_session):
    correct_unencrypted_signature = (str(999)  # account_id
                                     + str(500)  # amount
                                     + str(0)  # transaction_id
                                     + str(1)  # user_id
                                     + WEBHOOK_SECRET_KEY)
    encoded_signature = hashlib.sha256(correct_unencrypted_signature.encode()).hexdigest()
    simulated_request = {
        "transaction_id": "0",
        "account_id": 999,
        "user_id": 1,
        "amount": 500,
        "signature": encoded_signature
    }
    _, response = await app.asgi_client.post(
        '/webhooks/payment', json=simulated_request
    )
    assert response.status_code == 200
    assert response.json['payment_id']

async def test_webhook_payment_wrong_signature_fail(app, db_session):
    wrong_signature = "a random line"
    simulated_request = {
        "transaction_id": "0",
        "account_id": 1,
        "user_id": 1,
        "amount": 500,
        "signature": wrong_signature
    }
    _, response = await app.asgi_client.post(
        '/webhooks/payment', json=simulated_request
    )
    assert response.status_code == 403

async def test_webhook_payment_account_id_mismatch_fail(app, db_session):
    correct_unencrypted_signature = (str(1) # account_id
                         + str(500) # amount
                         + str(0) # transaction_id
                         + str(2) # user_id
                         + WEBHOOK_SECRET_KEY)
    encoded_signature = hashlib.sha256(correct_unencrypted_signature.encode()).hexdigest()
    simulated_request = {
        "transaction_id": "0",
        "account_id": 1,
        "user_id": 2,
        "amount": 500,
        "signature": encoded_signature
    }
    _, response = await app.asgi_client.post(
        '/webhooks/payment', json=simulated_request
    )
    assert response.status_code == 403

async def test_webhook_payment_no_duplicates_success(app, db_session):
    correct_unencrypted_signature = (str(1)  # account_id
                                     + str(500)  # amount
                                     + str(0)  # transaction_id
                                     + str(1)  # user_id
                                     + WEBHOOK_SECRET_KEY)
    encoded_signature = hashlib.sha256(correct_unencrypted_signature.encode()).hexdigest()
    simulated_request = {
        "transaction_id": "0",
        "account_id": 1,
        "user_id": 1,
        "amount": 500,
        "signature": encoded_signature
    }
    _, response = await app.asgi_client.post(
        '/webhooks/payment', json=simulated_request
    )
    assert response.status_code == 200
    assert response.json['payment_id']
    _, response = await app.asgi_client.post(
        '/webhooks/payment', json=simulated_request
    )
    assert response.json['status'] == 'already processed'