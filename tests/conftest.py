
import pytest

from src.api_framework.clients.api_client import APIClient


@pytest.fixture(scope="function")
def api_client():

    client = APIClient(
        base_url="https://jsonplaceholder.typicode.com"
    )

    yield client

    client.close()
