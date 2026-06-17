import httpx

BASE_URL = "http://127.0.0.1:8000"


class APIClient:
    def __init__(self, base_url: str = BASE_URL, timeout: float = 10.0):
        self.base_url = base_url
        self._client = httpx.Client(base_url=base_url, timeout=timeout)

    def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        r = self._client.request(method, path, **kwargs)
        r.raise_for_status()
        return r

    def get(self, path: str, params: dict | None = None):
        return self._request("GET", path, params=params).json()

    def post(self, path: str, data: dict):
        return self._request("POST", path, json=data).json()

    def put(self, path: str, data: dict):
        return self._request("PUT", path, json=data).json()

    def patch(self, path: str):
        return self._request("PATCH", path).json()

    def delete(self, path: str):
        self._request("DELETE", path)
