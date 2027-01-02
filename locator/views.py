import math

from django.db.models import Q
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_safe

from .models import ATM

EARTH_RADIUS_KM = 6_371.0
MAX_SEARCH_LENGTH = 100


def _coordinate(value: str | None, lower_bound: float, upper_bound: float) -> float | None:
    """Parse a finite coordinate within the supplied inclusive bounds."""
    try:
        coordinate = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(coordinate) or not lower_bound <= coordinate <= upper_bound:
        return None
    return coordinate


def _distance_km(latitude: float, longitude: float, atm: ATM) -> float:
    """Return the great-circle distance between a coordinate and an ATM."""
    atm_latitude = math.radians(atm.latitude)
    user_latitude = math.radians(latitude)
    latitude_delta = atm_latitude - user_latitude
    longitude_delta = math.radians(atm.longitude - longitude)

    haversine = (
        math.sin(latitude_delta / 2) ** 2
        + math.cos(user_latitude)
        * math.cos(atm_latitude)
        * math.sin(longitude_delta / 2) ** 2
    )
    # Floating-point rounding can put the haversine fraction just above 1.
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, haversine)))


def _filtered_atms(
    request: HttpRequest,
) -> tuple[str, str, float | None, float | None, list[ATM]]:
    """Apply the shared search, status, and optional distance filters."""
    query = request.GET.get("q", "").strip()[:MAX_SEARCH_LENGTH]
    status = request.GET.get("status", "all")
    latitude = _coordinate(request.GET.get("lat"), -90, 90)
    longitude = _coordinate(request.GET.get("lng"), -180, 180)

    # A partial location is not enough to calculate a meaningful distance.
    if latitude is None or longitude is None:
        latitude = longitude = None

    atms = ATM.objects.all()
    if query:
        atms = atms.filter(Q(bank_name__icontains=query) | Q(location__icontains=query))

    if status == "available":
        atms = atms.filter(is_functional=True, has_cash=True)
    elif status == "no_cash":
        atms = atms.filter(is_functional=True, has_cash=False)
    elif status == "out_of_service":
        atms = atms.filter(is_functional=False)
    else:
        status = "all"

    results = list(atms.order_by("bank_name", "location"))
    if latitude is not None and longitude is not None:
        for atm in results:
            atm.distance_km = _distance_km(latitude, longitude, atm)
        results.sort(key=lambda atm: atm.distance_km)

    return query, status, latitude, longitude, results


def _atm_data(atm: ATM) -> dict[str, object]:
    """Serialize an ATM and include its distance when one was calculated."""
    data: dict[str, object] = {
        "id": atm.id,
        "bank_name": atm.bank_name,
        "location": atm.location,
        "latitude": atm.latitude,
        "longitude": atm.longitude,
        "is_functional": atm.is_functional,
        "has_cash": atm.has_cash,
        "added_on": atm.added_on.isoformat(),
    }
    distance_km = getattr(atm, "distance_km", None)
    if distance_km is not None:
        data["distance_km"] = round(distance_km, 2)
    return data


@require_safe
def atm_list(request: HttpRequest) -> HttpResponse:
    query, status, latitude, longitude, atms = _filtered_atms(request)
    map_atms = [
        {
            "id": atm.id,
            "bank_name": atm.bank_name,
            "location": atm.location,
            "latitude": atm.latitude,
            "longitude": atm.longitude,
            "is_functional": atm.is_functional,
            "has_cash": atm.has_cash,
        }
        for atm in atms
    ]

    return render(
        request,
        "locator/atm_list.html",
        {
            "atms": atms,
            "map_atms": map_atms,
            "query": query,
            "status": status,
            "latitude": latitude,
            "longitude": longitude,
            "has_user_location": latitude is not None and longitude is not None,
        },
    )


@require_safe
def atm_detail(request: HttpRequest, atm_id: int) -> HttpResponse:
    atm = get_object_or_404(ATM, id=atm_id)
    return render(request, "locator/atm_detail.html", {"atm": atm})


@require_safe
def atm_api_list(request: HttpRequest) -> JsonResponse:
    _, _, _, _, atms = _filtered_atms(request)
    return JsonResponse({"count": len(atms), "results": [_atm_data(atm) for atm in atms]})


@require_safe
def atm_api_detail(request: HttpRequest, atm_id: int) -> JsonResponse:
    try:
        atm = ATM.objects.get(id=atm_id)
    except ATM.DoesNotExist:
        return JsonResponse({"error": "ATM not found."}, status=404)
    return JsonResponse(_atm_data(atm))
