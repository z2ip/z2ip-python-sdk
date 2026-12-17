import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class Z2ipError(Exception):
    def __init__(self, status: int, body: str):
        self.status = status
        self.body = body
        super().__init__(f"Z2IP API returned HTTP {status}")


class Z2ipClient:
    def __init__(self, api_key: str, base_url: str = "https://z2ip.com/api/v1", timeout: float = 60):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, body=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(self.base_url + path, data=data, method=method,
                          headers={"X-API-Key": self.api_key, "Accept": "application/json", "Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.load(response)
        except HTTPError as error:
            raise Z2ipError(error.code, error.read().decode("utf-8", errors="replace")) from error

    def list_ip_rules(self):
        return self._request("GET", "/resources/dynamic/ip-lists")

    def add_ip_rules(self, body):
        return self._request("POST", "/resources/dynamic/ip-lists/add", body)

    def delete_ip_rules(self, body):
        return self._request("POST", "/resources/dynamic/ip-lists/delete", body)

    def list_blocked_domains(self):
        return self._request("GET", "/resources/dynamic/blocked-domains")

    def add_blocked_domain(self, body):
        return self._request("POST", "/resources/dynamic/blocked-domains/add", body)

    def delete_blocked_domain(self, body):
        return self._request("POST", "/resources/dynamic/blocked-domains/delete", body)

    def update_ip_remark(self, body):
        return self._request("PATCH", "/resources/dynamic/ip-lists/remark", body)

    def update_domain_remark(self, body):
        return self._request("PATCH", "/resources/dynamic/blocked-domains/remark", body)
