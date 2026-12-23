"""Read-only network probes for common 3D-printer host APIs.

These probes only issue HTTP GET requests. They never send G-code or change
printer state. A successful response identifies an API family, not the
attached printer's electrical hardware or safe operating configuration.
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


def _get_json(base_url: str, path: str, timeout: float = 2.5):
    url = base_url.rstrip("/") + path
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "NovaPrint/0.2"})
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        return json.loads(response.read(1_000_000).decode("utf-8"))


def probe_network_printer(base_url: str, timeout: float = 2.5) -> list[ProbeResult]:
    """Probe Moonraker and RepRapFirmware endpoints without changing state."""
    results: list[ProbeResult] = []
    candidates = (
        ("moonraker", "/printer/info"),
        ("reprapfirmware", "/rr_status?type=2"),
    )
    for protocol, path in candidates:
        try:
            payload = _get_json(base_url, path, timeout)
            if protocol == "moonraker":
                info = payload.get("result", payload)
                state = info.get("state", "unknown") if isinstance(info, dict) else "unknown"
                valid = isinstance(info, dict) and ("state" in info or "software_version" in info)
                summary = f"Moonraker API antwortet; Zustand: {state}"
            else:
                valid = isinstance(payload, dict) and ("state" in payload or "boards" in payload)
                summary = "RepRapFirmware-Status-API antwortet"
            results.append(ProbeResult(protocol, base_url.rstrip("/") + path, valid, summary if valid else "Antwort erhalten, Format nicht eindeutig"))
        except (URLError, HTTPError, TimeoutError, ValueError, json.JSONDecodeError, OSError) as exc:
            results.append(ProbeResult(protocol, base_url.rstrip("/") + path, False, f"Nicht erkannt: {type(exc).__name__}"))
    return results
