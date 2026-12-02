"""Findort: geocoding and address search on OpenStreetMap. Standard library only.

    from findort import Findort
    findort = Findort("sk_...")
    place = findort.geocode("Bundesplatz 3, Bern")
    print(place.label, place.location.lat, place.location.lon)
"""

from __future__ import annotations

import json
import math
import socket
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Optional, Sequence, Tuple, Union

__all__ = ["Findort", "Place", "Location", "FindortError", "DEFAULT_BASE_URL"]
__version__ = "1.0.0"

DEFAULT_BASE_URL = "https://api.findort.ch"

Transport = Callable[[str, dict], Tuple[int, bytes]]


class FindortError(Exception):
    """API error. ``status`` is the HTTP status, ``code`` the Findort code (e.g. ``rate_limited``)."""

    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code


@dataclass(frozen=True)
class Location:
    lat: float
    lon: float

    def distance_to(self, other: "Location") -> float:
        """Distance in kilometres (haversine)."""
        r = 6371.0088
        d_lat = math.radians(other.lat - self.lat)
        d_lon = math.radians(other.lon - self.lon)
        a = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(self.lat)) * math.cos(math.radians(other.lat)) * math.sin(d_lon / 2) ** 2
        return 2 * r * math.asin(min(1.0, math.sqrt(a)))


@dataclass(frozen=True)
class Place:
    id: str
    label: str
    name: str
    type: str
    category: str
    location: Location
    address: dict = field(default_factory=dict)
    bbox: Optional[Tuple[float, float, float, float]] = None

    @classmethod
    def from_dict(cls, d: dict) -> "Place":
        loc = d.get("location") or {}
        bbox = d.get("bbox")
        return cls(
            id=d.get("id", ""),
            label=d.get("label", ""),
            name=d.get("name", ""),
            type=d.get("type", ""),
            category=d.get("category", ""),
            location=Location(float(loc.get("lat", 0)), float(loc.get("lon", 0))),
            address=dict(d.get("address") or {}),
            bbox=tuple(bbox) if bbox else None,
        )

    @property
    def street(self) -> Optional[str]:
        return self.address.get("street")

    @property
    def housenumber(self) -> Optional[str]:
        return self.address.get("housenumber")

    @property
    def postcode(self) -> Optional[str]:
        return self.address.get("postcode")

    @property
    def city(self) -> Optional[str]:
        return self.address.get("city") or self.address.get("locality")

    @property
    def country_code(self) -> Optional[str]:
        return self.address.get("countryCode")


def _fmt(v: Any) -> Optional[str]:
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)):
        return ",".join(str(x) for x in v)
    return str(v)


class Findort:
    def __init__(
        self,
        key: Optional[str] = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        lang: Optional[str] = None,
        country: Union[str, Sequence[str], None] = None,
        timeout: float = 8.0,
        min_length: int = 0,
        transport: Optional[Transport] = None,
    ):
        self.key = key
        self.base_url = base_url.rstrip("/")
        self.lang = lang
        self.country = country
        self.timeout = timeout
        self.min_length = min_length
        self._transport = transport or self._urllib

    def search(
        self,
        q: str,
        *,
        limit: Optional[int] = None,
        lang: Optional[str] = None,
        country: Union[str, Sequence[str], None] = None,
        near: Optional[Tuple[float, float]] = None,
        bbox: Optional[Sequence[float]] = None,
        types: Union[str, Iterable[str], None] = None,
        min_length: Optional[int] = None,
    ) -> list[Place]:
        """Search places by text. ``near`` is ``(lat, lon)``, ``bbox`` ``(minLon, minLat, maxLon, maxLat)``.

        Queries shorter than ``min_length`` characters (stripped) return ``[]`` without a request.
        """
        if len(q.strip()) < max(1, self.min_length if min_length is None else min_length):
            return []
        return self._get("/v1/search", {
            "q": q, "limit": limit, "lang": lang or self.lang, "country": country or self.country,
            "near": near, "bbox": bbox, "types": list(types) if types and not isinstance(types, str) else types,
        })

    def reverse(
        self, lat: float, lon: float, *, limit: Optional[int] = None, lang: Optional[str] = None,
        radius: Optional[float] = None, types: Union[str, Iterable[str], None] = None,
    ) -> list[Place]:
        """What is at this coordinate? ``radius`` in km."""
        return self._get("/v1/reverse", {
            "lat": lat, "lon": lon, "limit": limit, "lang": lang or self.lang, "radius": radius,
            "types": list(types) if types and not isinstance(types, str) else types,
        })

    def geocode(self, q: str, **kwargs: Any) -> Optional[Place]:
        """The single best match, or None."""
        kwargs["limit"] = 1
        results = self.search(q, **kwargs)
        return results[0] if results else None

    def _get(self, path: str, params: dict) -> list[Place]:
        query = {k: s for k, v in params.items() if (s := _fmt(v)) is not None}
        url = f"{self.base_url}{path}?{urllib.parse.urlencode(query)}"
        headers = {"Accept": "application/json", "User-Agent": f"findort-python/{__version__}"}
        if self.key:
            headers["Authorization"] = f"Bearer {self.key}"
        status, raw = self._transport(url, headers)
        try:
            data = json.loads(raw.decode("utf-8"))
        except ValueError:
            data = None
        if not 200 <= status < 300 or not isinstance(data, dict):
            err = (data or {}).get("error", {}) if isinstance(data, dict) else {}
            raise FindortError(status, err.get("code", "http_error"), err.get("message", f"HTTP {status}"))
        return [Place.from_dict(r) for r in data.get("results", [])]

    def _urllib(self, url: str, headers: dict) -> Tuple[int, bytes]:
        req = urllib.request.Request(url, headers=headers)
        try:
            with _OPENER.open(req, timeout=self.timeout) as res:
                return res.status, res.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
        except (TimeoutError, socket.timeout) as e:
            raise FindortError(0, "timeout", f"No answer within {self.timeout} s") from e
        except urllib.error.URLError as e:
            if isinstance(e.reason, (TimeoutError, socket.timeout)):
                raise FindortError(0, "timeout", f"No answer within {self.timeout} s") from e
            raise FindortError(0, "network_error", f"Request failed: {e.reason}") from e


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """The API never redirects; following one could send the key to another address."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        raise FindortError(code, "redirect_refused", f"The API answered with a redirect to {newurl}; check base_url")


_OPENER = urllib.request.build_opener(_NoRedirect)
