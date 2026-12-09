def test_get_users(api_client):


    response = api_client.get("/users", timeout=10)

    # Validate status code
    assert response.status_code == 200

    # Convert JSON response into Python data
    users = response.json()

    # Check if the response contains at least one user
    assert len(users) > 0
    # Check if the users list contains users name
    assert "name" in users[0]

    ## just for understanding what is happening print statements can be removed ##
    print(type(users))
    print(users[0]["name"])
    print(response.status_code)
    print(type(response.json()))
    print(response.json()[0])

def test_validate_response_structure(api_client):
    response = api_client.get("/users", timeout=10)
    # Convert JSON response into Python data
    users = response.json()
    # Validate response structure
    assert isinstance(users, list)
    assert len(users) > 0

    # Validate first user
    first_user = users[0]

    assert "id" in first_user
    assert isinstance(first_user["id"], int)

    assert "name" in first_user
    assert isinstance(first_user["name"], str)

    assert "email" in first_user
    assert isinstance(first_user["email"], str)

def test_get_user_by_id(api_client):
    response = api_client.get("/users/1")

    assert response.status_code == 200

    user = response.json()

    assert isinstance(user, dict)
    assert user["id"] == 1
    assert isinstance(user["name"], str)
    assert isinstance(user["email"], str)

def test_user_found(api_client):
    response = api_client.get("/users/999")
    if response.status_code == 200:
        users = response.json()
        print(users[999]["name"])
    else:
        print(response.status_code)

def test_user_id_2(api_client):
    """ two ways to do it
    1.
    response = api_client.get("/users/2")

    assert response.status_code == 200
    users = response.json()
    # Validate response structure
    assert isinstance(users, dict)
    assert users["id"] == 2
    assert "name" in users
    assert isinstance(users["name"], str)

    2.
    """

    response = api_client.get("/users")

    assert response.status_code == 200
    users = response.json()

    # Validate response structure
    assert isinstance(users, list)
    assert len(users) > 0
    user_2 = users[1]

    assert "name" in user_2
    assert isinstance(user_2["name"], str)
    print(user_2["name"])
    print(response.json()[1])

def test_user_id_10(api_client):
    response = api_client.get("/users/10")

    assert response.status_code == 200
    users = response.json()
    # Validate response structure
    assert isinstance(users, dict)
    assert users["id"] == 10
    assert "email"in users
    assert isinstance(users["email"], str)
    assert "@" in users["email"], f"Invalid email: {users['email']}"

def test_user_not_found(api_client):
    response = api_client.get("/users/9999")

    assert response.status_code == 404

def test_unique_user_ids(api_client):
    response = api_client.get("/users")
    assert response.status_code == 200
    users = response.json()
    # Validate response structure
    assert isinstance(users, list)

    user_ids = set()

    for user in users:
        user_ids.add(user["id"])
    assert len(user_ids) == len(users)

    print(user_ids)

def test_all_users_have_an_email(api_client):
    response = api_client.get("/users")
    assert response.status_code == 200
    users = response.json()
    # Validate response structure
    assert isinstance(users, list)

    user_emails = []

    for user in users:
        assert "email" in user
        assert isinstance(user["email"], str)
        assert "@" in user["email"]
        user_emails.append(user["email"])

    assert len(user_emails) == len(users)
    print(user_emails)