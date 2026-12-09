
def test_adding_a_user(api_client):
    user_data = {
        "name": "Piu Roy",
        "username": "piu",
        "email": "piu@example.com"
    }
    response = api_client.post("/users", json=user_data)

    # Validate status code
    assert response.status_code == 201

    # Convert JSON response into Python data
    created_user = response.json()

    assert isinstance(created_user, dict)

    assert created_user["name"] == "Piu Roy"
    assert created_user["email"] == "piu@example.com"
