import pytest
import requests
from src.api_framework.utils.validators import (
    validate_status_code,
    validate_data_type,
    validate_keys
)

def test_user_response(api_client):
    response = api_client.get("/users/5", timeout=10)

    #Status code is 200
    validate_status_code(response, 200)
    user = response.json()

    #Response is a dictionary.
    validate_data_type(user, dict)

    #Response contains all these keys: id, name, username, email, address, phone, website, company.
    expected_keys = ["name", "id", "username", "email", "address", "phone", "website", "company"]
    validate_keys(user,expected_keys)
    #for key in expected_keys:
    #    assert key in user

    #ID is exactly 5
    assert user["id"] == 5

    #Name, username and email are strings.
    for key in ["name","username","email"]:
        assert isinstance(user[key], str)

    #Address is another dictionary
    assert isinstance(user["address"], dict)

    #Address contains street, city, zipcode, and geo.
    user_address_key = ["street","city","zipcode","geo"]
    validate_keys(user["address"],user_address_key )


    #Geo contains latitude and longitude
    geo = user["address"]["geo"]
    assert isinstance(geo, dict)
    assert "lat" in geo
    assert "lng" in geo

    #Validate that latitude and longitude are strings that can be converted to floats.
    assert isinstance(geo["lat"], str)
    assert isinstance(geo["lng"], str)
    latitude = float(geo["lat"])
    longitude = float(geo["lng"])


def test_all_users_and_email(api_client):
    #Retrieves all users
    response = api_client.get("/users", timeout=10)

    # Status code is 200
    validate_status_code(response, 200)
    users = response.json()

    # Response is a list.
    validate_data_type(users, list)
    #Checks there are exactly 10 users.
    assert len(users) == 10
    #Checks every user has a unique ID.
    user_id = set()
    for user in users:
        user_id.add(user["id"])

    assert len(user_id) == len(users)

    #Checks every user has a non-empty name.
    for user in users:
        assert "name" in user
        assert isinstance(user["name"], str)
        assert user["name"].strip() != ""

    #Checks every email contains @
    #Checks every email ends with .com, .net, or .org.
    invalid_emails = []
    for user in users:
        assert "email" in user
        assert isinstance(user["email"],str)
        email = user["email"]

        if "@" not in email or not email.endswith((".com", ".net", ".org")):
            invalid_emails.append(email)


    assert len(invalid_emails) != 0, f"Invalid emails found: {invalid_emails}"

def test_filter_post_by_user_id(api_client):
    #Retrieves posts belonging to user ID 1
    response = api_client.get("/posts?userId=1", timeout=10)

    # Status code is 200
    validate_status_code(response, 200)
    posts = response.json()

    # Response is a list.
    validate_data_type(posts, list)
    # Checks the list is not empty.
    assert len(posts)>0

    #Checks every post has userId == 1.
    for post in posts:
       user_id = post["userId"]
       assert user_id == 1
       #Checks every post has a title and body.
       validate_keys(post,["title","body"])
       #Checks title and body are strings.
       assert isinstance(post["title"], str)
       assert isinstance(post["body"], str)

    #Check that no post has a duplicate ID.
    user_id = set()
    for post in posts:
        user_id.add(post["id"])

    assert len(user_id) == len(posts)

def test_using_query_parameter(api_client):
    #Retrieves comments for post ID 1.
    response = api_client.get("/comments?postId=1")
    #Checks status code is 200.
    validate_status_code(response, 200)

    comments = response.json()
    validate_data_type(comments,list)
    assert len(comments)>0

    #Checks every comment belongs to post ID 1.
    for comment in comments:
        assert comment["postId"] == 1

        #Checks every comment has an email.
        validate_keys(comment,["email"])

        #Checks every email is a string and contains @.
        assert isinstance(comment["email"], str)
        assert "@" in comment["email"]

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
    validate_status_code(response, 201)
    created_post = response.json()
    #Response is a dictionary.
    validate_data_type(created_post, dict)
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
    validate_status_code(response, 200)
    #Response is a dictionary.
    updated_post = response.json()
    validate_data_type(updated_post, dict)
    #ID remains 1.
    assert updated_post["id"] == 1
    #Title and body contain the updated values.
    assert updated_post["title"] == test_data["title"]
    assert updated_post["body"] == test_data["body"]

@pytest.mark.parametrize("end_points",["/users/999","/posts/999","/comments/999"])
def test_parameterized_negative_test(api_client, end_points):
    response = api_client.get(end_points, timeout=10)
    # Handle the exception
    validate_status_code(response, 404)

@pytest.mark.parametrize("payloads",[{"userId": 1},{"title": "API Testing"},{}])
def test_post_request_with_missing_or_empty_field(api_client,payloads):

    #Send a POST request to /posts.
    response = api_client.post("/posts", json=payloads)
    #Check the response status code.
    validate_status_code(response, 201)
    #Check that the response body is valid JSON.
    post_body = response.json()
    #Observe whether the API accepts or rejects the incomplete data.
    validate_data_type(post_body, dict)
    assert "id" in post_body
    assert isinstance(post_body["id"], int)
