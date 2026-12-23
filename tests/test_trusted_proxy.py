from django.http import HttpResponse
from django.test import RequestFactory, override_settings

from apps.core.middleware import TrustedProxyMiddleware


def _ip(meta, count, header=""):
    seen = {}

    def view(request):
        seen["ip"] = request.META.get("REMOTE_ADDR")
        return HttpResponse()

    with override_settings(TRUSTED_PROXY_COUNT=count, CLIENT_IP_HEADER=header):
        mw = TrustedProxyMiddleware(view)
    request = RequestFactory().get("/", **meta)
    mw(request)
    return seen["ip"]


def test_default_ignores_forwarded_header():
    assert _ip({"REMOTE_ADDR": "10.0.0.2", "HTTP_X_FORWARDED_FOR": "1.2.3.4"}, 0) == "10.0.0.2"


def test_one_proxy_uses_last_hop_not_spoofed_entries():
    meta = {"REMOTE_ADDR": "172.18.0.5", "HTTP_X_FORWARDED_FOR": "6.6.6.6, 203.0.113.7"}
    assert _ip(meta, 1) == "203.0.113.7"


def test_missing_header_keeps_remote_addr():
    assert _ip({"REMOTE_ADDR": "172.18.0.5"}, 1) == "172.18.0.5"


def test_fewer_hops_than_proxies_keeps_remote_addr():
    assert _ip({"REMOTE_ADDR": "172.18.0.5", "HTTP_X_FORWARDED_FOR": "203.0.113.7"}, 2) == "172.18.0.5"


def test_cloudflare_header_gives_the_client_address():
    meta = {"REMOTE_ADDR": "172.19.0.3", "HTTP_CF_CONNECTING_IP": "203.0.113.9", "HTTP_X_FORWARDED_FOR": "6.6.6.6, 198.51.100.1"}
    assert _ip(meta, 1, "CF-Connecting-IP") == "203.0.113.9"


def test_cloudflare_header_accepts_ipv6():
    meta = {"REMOTE_ADDR": "172.19.0.3", "HTTP_CF_CONNECTING_IP": "2001:db8::7"}
    assert _ip(meta, 0, "CF-Connecting-IP") == "2001:db8::7"


def test_invalid_header_value_falls_back_to_forwarded_for():
    meta = {"REMOTE_ADDR": "172.19.0.3", "HTTP_CF_CONNECTING_IP": "not-an-ip", "HTTP_X_FORWARDED_FOR": "203.0.113.7"}
    assert _ip(meta, 1, "CF-Connecting-IP") == "203.0.113.7"


def test_header_is_ignored_unless_configured():
    meta = {"REMOTE_ADDR": "10.0.0.2", "HTTP_CF_CONNECTING_IP": "1.2.3.4"}
    assert _ip(meta, 0) == "10.0.0.2"
