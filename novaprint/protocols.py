"""Read-only network probes for common 3D-printer host APIs.

Only HTTP GET requests are issued. No G-code, print, motion, heater, fan,
upload, or firmware commands are sent. Detection identifies a host API only.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class ProbeResult:
    protocol: str
    endpoint: str
    detected: bool
    summary: str


def _get_json(base_url: str, path: str, timeout: float = 2.5, headers: dict | None = None):
    url = base_url.rstrip("/") + path
    request_headers = {"Accept": "application/json", "User-Agent": "NovaPrint/0.3"}
    if headers:
        request_headers.update(headers)
    request = Request(url, headers=request_headers, method="GET")
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        raw = response.read(1_000_000).decode("utf-8")
        return json.loads(raw)


def _failed(protocol: str, endpoint: str, exc: Exception) -> ProbeResult:
    if isinstance(exc, HTTPError) and exc.code in (401, 403):
        message = "Authentifizierung erforderlich oder Zugriff verweigert"
    else:
        message = f"Nicht erkannt: {type(exc).__name__}"
    return ProbeResult(protocol, endpoint, False, message)


def probe_network_printer(
    base_url: str,
    timeout: float = 2.5,
    octoprint_api_key: str | None = None,
) -> list[ProbeResult]:
    """Probe Moonraker, RepRapFirmware and OctoPrint using GET only.

    The optional OctoPrint API key is used in-memory for this call and is
    never written to NovaPrint settings.
    """
    base = base_url.rstrip("/")
    results: list[ProbeResult] = []

    moonraker_path = "/printer/info"
    try:
        payload = _get_json(base, moonraker_path, timeout)
        info = payload.get("result", payload) if isinstance(payload, dict) else {}
        valid = isinstance(info, dict) and ("state" in info or "software_version" in info)
        state = info.get("state", "unknown") if isinstance(info, dict) else "unknown"
        summary = f"Moonraker API antwortet; Zustand: {state}" if valid else "Antwortformat nicht eindeutig"
        results.append(ProbeResult("moonraker", base + moonraker_path, valid, summary))
    except (URLError, HTTPError, TimeoutError, ValueError, json.JSONDecodeError, OSError) as exc:
        results.append(_failed("moonraker", base + moonraker_path, exc))

    rrf_path = "/rr_status?type=2"
    try:
        payload = _get_json(base, rrf_path, timeout)
        valid = isinstance(payload, dict) and any(
            key in payload for key in ("status", "state", "coords", "temps", "boards", "params")
        )
        summary = "RepRapFirmware-Status-API antwortet" if valid else "Antwortformat nicht eindeutig"
        results.append(ProbeResult("reprapfirmware", base + rrf_path, valid, summary))
    except (URLError, HTTPError, TimeoutError, ValueError, json.JSONDecodeError, OSError) as exc:
        results.append(_failed("reprapfirmware", base + rrf_path, exc))

    octo_path = "/api/version"
    headers = {"X-Api-Key": octoprint_api_key} if octoprint_api_key else None
    try:
        payload = _get_json(base, octo_path, timeout, headers)
        valid = isinstance(payload, dict) and ("server" in payload or "api" in payload)
        version = payload.get("server", "unbekannt") if isinstance(payload, dict) else "unbekannt"
        summary = f"OctoPrint API antwortet; Serverversion: {version}" if valid else "Antwortformat nicht eindeutig"
        results.append(ProbeResult("octoprint", base + octo_path, valid, summary))
    except (URLError, HTTPError, TimeoutError, ValueError, json.JSONDecodeError, OSError) as exc:
        results.append(_failed("octoprint", base + octo_path, exc))

    return results
