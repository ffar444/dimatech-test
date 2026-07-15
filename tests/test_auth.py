from sanic import headers



async def test_ping_route(app):
    _, response = await app.asgi_client.get('/ping')
    assert response.status == 200
    assert response.json['status'] == 'ok'
    assert response.json['message'] == 'Up and running!'

async def test_login_user_success(app, db_session):
    payload = {'email': 'user@test.com', 'password': 'password123'}
    _, response = await app.asgi_client.post('/login/user', json=payload)
    assert response.status == 200
    assert "access_token" in response.json
    assert response.json["token_type"] == "Bearer"

async def test_login_user_fail(app, db_session):
    payload = {'email': 'whatever', 'password': 'password456'}
    _, response = await app.asgi_client.post('/login/user', json=payload)
    assert response.status == 401

async def test_me_no_token(app):
    payload = {'email': 'user@test.com', 'password': 'password123'}
    _, response = await app.asgi_client.get('/me')
    assert response.status == 401

async def test_me_authorized_success(app, db_session):
    payload = {'email': 'user@test.com', 'password': 'password123'}
    _, login_response = await app.asgi_client.post('/login/user', json=payload)
    token = login_response.json['access_token']
    headers = {'Authorization': 'Bearer ' + token}
    _, me_response = await app.asgi_client.get('/me', headers=headers)
    assert login_response.status == 200
    assert me_response.json["email"] == "user@test.com"
    assert me_response.json["role"] == "user"



