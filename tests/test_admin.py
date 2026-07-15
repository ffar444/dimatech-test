async def get_admin_token(app):
    payload = {"email": "admin@test.com", "password": "password123"}
    _, response = await app.asgi_client.post(
        '/login/admin', json=payload
    )
    return response.json['access_token']

async def test_admin_me_success(app, db_session):
    token = await get_admin_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get(
        '/me', headers=headers
    )
    assert response.status_code == 200
    assert response.json['email'] == 'admin@test.com'
    assert response.json['role'] == 'admin'

async def test_admin_me_fail(app):
    _, response = await app.asgi_client.get(
        '/me', headers={'Authorization': 'Bearer wrongtoken'}
    )
    assert response.status_code == 401

async def test_admin_get_user_list(app, db_session):
    token = await get_admin_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get(
        '/admin/users', headers=headers
    )
    assert response.status_code == 200
    assert response.json[0]['id']
    assert response.json[0]['email']
    assert response.json[0]['full_name']
    assert response.json[0]['accounts']

async def test_admin_crud(app, db_session):
    token = await get_admin_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    user = {"email": "temp@test.com", "full_name": "Test Test", "password": "password123"}
    _, response = await app.asgi_client.post(
        '/admin/users', json=user, headers=headers
    )
    assert response.status_code == 201
    user_id = response.json['user_id']
    updated_user = {"email": "temp2@test.com", "full_name": "Test2 Test2", "password": "password123456"}
    _, response = await app.asgi_client.put(
        f'/admin/users/{user_id}', json=updated_user, headers=headers
    )
    assert response.status_code == 200
    assert response.json['user_id'] == user_id
    _, response = await app.asgi_client.delete(
        f'/admin/users/{user_id}', headers=headers
    )
    assert response.status_code == 200
    assert response.json['user_id'] == user_id

async def test_admin_cannot_access_user_routes(app, db_session):
    token = await get_admin_token(app)
    headers = {'Authorization': 'Bearer ' + token}
    _, response = await app.asgi_client.get('/accounts', headers=headers)
    assert response.status_code == 403