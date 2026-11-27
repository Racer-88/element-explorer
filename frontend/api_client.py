import requests

API_URL = "http://127.0.0.1:8000/api/elements"
TIMEOUT = 5


def get_elements(search=""):
    response = requests.get(API_URL, params={"search": search}, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def get_element(element_id):
    response = requests.get(f"{API_URL}/{element_id}", timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def create_element(data):
    response = requests.post(API_URL, json=data, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def update_element(element_id, data):
    response = requests.put(f"{API_URL}/{element_id}", json=data, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def delete_element(element_id):
    response = requests.delete(f"{API_URL}/{element_id}", timeout=TIMEOUT)
    response.raise_for_status()
