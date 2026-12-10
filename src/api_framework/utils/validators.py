def validate_status_code(response, expected_status_code):
    assert response.status_code == expected_status_code

def validate_data_type(response_data, expected_type):
    assert isinstance(response_data, expected_type)

def validate_keys(data, expected_keys):
    assert isinstance(data,dict)
    for key in expected_keys:
        assert key in data