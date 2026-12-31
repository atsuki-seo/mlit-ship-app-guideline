from __future__ import annotations

import math

from proximity_warn.types import LatLon

EARTH_M = 6_371_000.0
GEOHASH_BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"


def distance_m(a: LatLon, b: LatLon) -> float:
    lat1 = math.radians(a.lat)
    lat2 = math.radians(b.lat)
    dlat = lat2 - lat1
    dlon = math.radians(b.lon - a.lon)
    h = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * EARTH_M * math.asin(min(1.0, math.sqrt(h)))


def heading_deg(a: LatLon, b: LatLon) -> float:
    lat1 = math.radians(a.lat)
    lat2 = math.radians(b.lat)
    dlon = math.radians(b.lon - a.lon)
    x = math.sin(dlon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    return (math.degrees(math.atan2(x, y)) + 360.0) % 360.0


def encode_geohash(position: LatLon, precision: int = 5) -> str:
    lat_range = [-90.0, 90.0]
    lon_range = [-180.0, 180.0]
    bits = 0
    bit_count = 0
    even = True
    chars: list[str] = []
    while len(chars) < precision:
        if even:
            mid = (lon_range[0] + lon_range[1]) / 2
            if position.lon >= mid:
                bits = (bits << 1) | 1
                lon_range[0] = mid
            else:
                bits = bits << 1
                lon_range[1] = mid
        else:
            mid = (lat_range[0] + lat_range[1]) / 2
            if position.lat >= mid:
                bits = (bits << 1) | 1
                lat_range[0] = mid
            else:
                bits = bits << 1
                lat_range[1] = mid
        even = not even
        bit_count += 1
        if bit_count == 5:
            chars.append(GEOHASH_BASE32[bits])
            bits = 0
            bit_count = 0
    return "".join(chars)


def geohash_bbox(cell: str) -> tuple[float, float, float, float]:
    lat_range = [-90.0, 90.0]
    lon_range = [-180.0, 180.0]
    even = True
    for char in cell:
        idx = GEOHASH_BASE32.index(char)
        for mask in (16, 8, 4, 2, 1):
            if even:
                mid = (lon_range[0] + lon_range[1]) / 2
                if idx & mask:
                    lon_range[0] = mid
                else:
                    lon_range[1] = mid
            else:
                mid = (lat_range[0] + lat_range[1]) / 2
                if idx & mask:
                    lat_range[0] = mid
                else:
                    lat_range[1] = mid
            even = not even
    return lon_range[0], lat_range[0], lon_range[1], lat_range[1]


def neighbors(cell: str) -> tuple[str, ...]:
    west, south, east, north = geohash_bbox(cell)
    lat_span = north - south
    lon_span = east - west
    lat_c = (south + north) / 2
    lon_c = (west + east) / 2
    precision = len(cell)
    found: list[str] = []
    for dlat in (-1, 0, 1):
        for dlon in (-1, 0, 1):
            lat = min(89.999, max(-89.999, lat_c + dlat * lat_span))
            lon = ((lon_c + dlon * lon_span + 180) % 360) - 180
            found.append(encode_geohash(LatLon(lat, lon), precision))
    # preserve order, unique
    seen: set[str] = set()
    ordered: list[str] = []
    for item in found:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return tuple(ordered)


def offset_m(origin: LatLon, north_m: float, east_m: float) -> LatLon:
    dlat = north_m / 111_320.0
    dl = 111_320.0 * math.cos(math.radians(origin.lat))
    dlon = east_m / dl if dl else 0.0
    return LatLon(origin.lat + dlat, origin.lon + dlon)
