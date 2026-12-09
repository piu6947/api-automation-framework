def test_user_response(api_client):
    response = api_client.get("/users/5", timeout=10)

    #Status code is 200
    assert response.status_code == 200
    user = response.json()

    #Response is a dictionary.
    assert isinstance(user, dict)

    #Response contains all these keys: id, name, username, email, address, phone, website, company.
    expected_keys = ["name", "id", "username", "email", "address", "phone", "website", "company"]
    for key in expected_keys:
        assert key in user

    #ID is exactly 5
    assert user["id"] == 5

    #Name, username and email are strings.
    for key in ["name","username","email"]:
        assert isinstance(user[key], str)

    #Address is another dictionary
    assert isinstance(user["address"], dict)

    #Address contains street, city, zipcode, and geo.
    user_address_key = user["address"]
    assert "street" in user_address_key
    assert "city" in user_address_key
    assert "zipcode" in user_address_key
    assert "geo" in user_address_key

    #Geo contains latitude and longitude
    geo = user_address_key["geo"]
    assert isinstance(geo, dict)
    assert "lat" in geo
    assert "lng" in geo

    #Validate that latitude and longitude are strings that can be converted to floats.
    assert isinstance(geo["lat"], str)
    assert isinstance(geo["lng"], str)

    print(float(geo["lat"]))
    print(float(geo["lng"]))

def test_all_users_and_email(api_client):
    #Retrieves all users
    response = api_client.get("/users", timeout=10)

    # Status code is 200
    assert response.status_code == 200
    user = response.json()

    # Response is a list.
    assert isinstance(user, list)
    #Checks there are exactly 10 users.
    assert len(user) == 10
    #Checks every user has a unique ID.
    user_id = set()
    for key in user:
        user_id.add(key)

    assert len(user_id) == len(user)

    #Checks every user has a non-empty name.
    for key in user:
        assert "name" in key
        assert isinstance(key["name"], str)
        assert key["name"].strip() != ""

    #Checks every email contains @
    #Checks every email ends with .com, .net, or .org.
    invalid_email = []
    for key in user:
        assert "email" in user
        assert isinstance(key["email"],str)
        assert "@" in key["email"]
        assert key["email"].endswith(".com", ".net", ".org")
        if not "@" in key["email"] and not key["email"].endswith(".com", ".net", ".org"):
            invalid_email.append(key["email"])

    assert len(invalid_email) == 0

def test_filter_post_by_user_id(api_client):
    #Retrieves posts belonging to user ID 1
    response = api_client.get("/posts?userId=1", timeout=10)

    # Status code is 200
    assert response.status_code == 200
    posts = response.json()

    # Response is a list.
    assert isinstance(posts, list)
    # Checks the list is not empty.
    assert len(posts)>0

    #Checks every post has userId == 1.
    for key in posts:
       user_id = key["userId"]
       assert user_id == 1
       #Checks every post has a title and body.
       assert "title" in key
       assert "body" in key
       #Checks title and body are strings.
       assert isinstance(key["title"], str)
       assert isinstance(key["body"], str)

    #Check that no post has a duplicate ID.
    user_id = set()
    for key in posts:
        user_id.add(key["id"])

    assert len(user_id) == len(posts)

def test_using_query_parameter(api_client):
    #Retrieves comments for post ID 1.
    response = api_client.get("/comments?postId=1")
    #Checks status code is 200.
    assert response.status_code == 200

    comments = response.json()
    assert isinstance(comments,list)
    assert len(comments)>0

    #Checks every comment belongs to post ID 1.
    for comment in comments:
        assert comment["postId"] == 1

        #Checks every comment has an email.
        assert "email" in comment

        #Checks every email is a string and contains @.
        assert isinstance(comment["email"], str) and "@" in comment["email"]

        #Checks every comment has a non-empty body.
        assert "body" in comment
        assert isinstance(comment["body"], str)
        assert comment["body"].strip() != ""

    #Verify that the response contains exactly 5 comments
    assert len(comments) == 5

def test_post_with_validation(api_client):
    user_data = {
        "userId": 1,
        "title": "API Automation Testing",
        "body": "Learning advanced API testing"
    }
    response = api_client.post("/posts",json=user_data)
    #Status code is 201.
    assert response.status_code == 201
    created_post = response.json()
    #Response is a dictionary.
    assert isinstance(created_post, dict)
    #Response contains all three submitted fields.
    for data in user_data:
        assert data in created_post

    #Returned values match the submitted values.

    assert created_post["userId"] == 1
    assert created_post["title"] == "API Automation Testing"
    assert created_post["body"] == "Learning advanced API testing"

    #Response contains an id.
    assert "id" in created_post

    #Returned ID is an integer.
    assert isinstance(created_post["id"], int)

    #Verify the response contains no unexpected fields.
    assert len(created_post) == 4
    expected_keys = ["userId","title","body","id"]
    assert set(created_post.keys()) == set(expected_keys)

def test_updating_an_existing_post(api_client):
    test_data={
        "id": 1,
        "userId": 1,
        "title": "Updated API Test",
        "body": "Testing PUT operation"
    }

    response = api_client.put("/posts/1", json=test_data)
    #Status code is 200.
    assert response.status_code == 200
    #Response is a dictionary.
    updated_post = response.json()
    assert isinstance(updated_post,dict)
    #ID remains 1.
    assert updated_post["id"] == 1
    #Title and body contain the updated values.
    assert updated_post["title"] == test_data["title"]
    assert updated_post["body"] == test_data["body"]

@pytest.mark.parametrize("test_data",["/users/999","/posts/999","/comments/999"])
def test_parameterized_negative_test(api_client, test_data):
    try:
        response = api_client.get(test_data, timeout=10)
    except requests.RequestException as e:
        pytest.fail(f"Request failed: {e}")

    assert response.status_code == 404