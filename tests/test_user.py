
async def get_user_token(app):
    payload = {"email": "user@test.com", "password": "password123"}
    _, response = await app.asgi_client.post(
        '/login/user', json=payload
    )
    return response.json['access_token']

async def test_user_me_success(app, db_session):
    token = await get_user_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get(
        '/me', headers=headers
    )
    assert response.status_code == 200
    assert response.json['email'] == 'user@test.com'
    assert response.json['role'] == 'user'

async def test_user_me_fail(app):
    _, response = await app.asgi_client.get(
        '/me', headers={'Authorization': 'Bearer wrongtoken'}
    )
    assert response.status_code == 401

async def test_user_accounts_success(app, db_session):
    token = await get_user_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get(
        '/accounts', headers=headers
    )
    assert response.status_code == 200
    assert isinstance(response.json, list)
    assert response.json[0]['balance'] == '0.00'

async def test_user_payments_success(app, db_session):
    token = await get_user_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get(
        '/payments', headers=headers
    )
    assert response.status_code == 200
    assert isinstance(response.json, list)

async def test_user_cannot_access_admin_routes(app, db_session):
    token = await get_user_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get('/admin/users', headers=headers)
    assert response.status_code == 403