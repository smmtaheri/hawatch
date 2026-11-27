"""Small, data-derived SEO copy builders shared by catalog and HTML views.

The catalog identity is the source for a page subject.  Forecast wording is
only added when there is an actual persisted forecast window; no provider
claim, date range, or editorial paragraph is invented for a sparse record.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from django.conf import settings
from django.utils import timezone as django_timezone

from hawatch.common.time import estimate_route_duration_minutes, to_fa_digits
from hawatch.modules.routes.timing import route_mean_elevation_m
from hawatch.modules.catalog.identity import public_point_display_name, public_route_label
from hawatch.modules.forecasts.models import ForecastRecord, WeatherPoint
from hawatch.modules.routes.models import Route


_INTERNAL_COPY_RE = re.compile(
    r"عارضه|نقطه|نقاط|مبدأ|مبدا|مقصد|\b(?:landmark|waypoint|trailhead)\b",
    re.IGNORECASE,
)


def _bounded_copy(value: str, limit: int) -> str:
    value = " ".join(value.split())
    if len(value) <= limit:
        return value
    return f"{value[: limit - 1].rstrip()}…"


@dataclass(frozen=True)
class ForecastSeoContext:
    temperature_c: int | None = None
    condition_label: str | None = None
    icon: str | None = None


def point_forecast_context(point: WeatherPoint) -> ForecastSeoContext:
    """Return only the real, future forecast coverage available for a point."""

    now = django_timezone.now()
    records = ForecastRecord.objects.filter(weather_point=point, forecast_at__gte=now)
    first = records.order_by("forecast_at").only(
        "forecast_at",
        "temperature_c",
        "apparent_temperature_c",
        "condition_label",
        "icon",
    ).first()
    if first is None:
        return ForecastSeoContext()
    return ForecastSeoContext(
        temperature_c=first.apparent_temperature_c if getattr(settings, "HAWATCH_NEW_DESIGN", False) else first.temperature_c,
        condition_label=first.condition_label or None,
        icon=first.icon or None,
    )


def point_subject(point: WeatherPoint) -> str:
    """Use the place's own name; catalog type and route role stay internal."""

    return public_point_display_name(point)


def point_subtitle(point: WeatherPoint) -> str:
    subject = point_subject(point)
    pieces = [f"پیش‌بینی آب‌وهوای {subject}"]
    if point.elevation_m is not None:
        pieces.append(f"در ارتفاع {to_fa_digits(point.elevation_m)} متر")
    return " ".join(pieces)


def point_seo_copy(point: WeatherPoint) -> dict[str, str | None]:
    forecast = point_forecast_context(point)
    subtitle = point_subtitle(point)
    subject = point_subject(point)
    description = f"پیش‌بینی آب‌وهوای {subject}"
    if point.elevation_m is not None:
        description += f" در ارتفاع {to_fa_digits(point.elevation_m)} متر"
    if point.region:
        description += f" در {point.region}"
    description += "؛ دما، باد، تندباد، بارش، برف و وضعیت ساعتی."
    forecast_summary = None
    if forecast.temperature_c is not None and forecast.condition_label:
        forecast_summary = (
            f"{forecast.icon or ''} {forecast.condition_label}؛ حدود "
            f"{to_fa_digits(forecast.temperature_c)} درجه در نزدیک‌ترین بازهٔ پیش‌بینی."
        ).strip()
    seo_title = point.seo_title.strip()
    seo_description = point.seo_description.strip()
    seo_content = point.seo_content.strip()
    if _INTERNAL_COPY_RE.search(seo_title):
        seo_title = ""
    if _INTERNAL_COPY_RE.search(seo_description):
        seo_description = ""
    if _INTERNAL_COPY_RE.search(seo_content):
        seo_content = ""
    return {
        "title": _bounded_copy(seo_title or f"آب‌وهوای {subject}؛ دما، باد و بارش | هواچ", 160),
        "description": _bounded_copy(seo_description or description, 320),
        "subtitle": subtitle,
        "h1": f"آب‌وهوای {subject}",
        "content": seo_content or None,
        "forecast_summary": forecast_summary,
    }


def route_seo_copy(route: Route, *, points=None) -> dict[str, str | None]:
    subject = public_route_label(route.title)
    origin = public_route_label(route.origin)
    target = public_route_label(route.target_label)
    if route.origin_weather_point_id:
        origin = public_point_display_name(route.origin_weather_point)
    route_subject = subject if subject.startswith("مسیر") else f"مسیر {subject}"
    route_points = points if points is not None else list(route.points.select_related("weather_point").all())
    duration_minutes = estimate_route_duration_minutes(
        float(route.distance_km) if route.distance_km is not None else None,
        route.ascent_m,
        route.descent_m,
        "متوسط",
        mean_elevation_m=route_mean_elevation_m(route_points),
        fallback_medium_minutes=route.one_way_minutes,
    )
    duration = f"زمان یک‌طرفه حدود {to_fa_digits(duration_minutes)} دقیقه" if duration_minutes else None
    subtitle = f"پیش‌بینی آب‌وهوای {route_subject} از {origin} تا {target}"
    pieces = [subtitle]
    if route.region:
        pieces.append(f"منطقهٔ {route.region}")
    if route.distance_km is not None:
        pieces.append(f"مسافت {to_fa_digits(route.distance_km)} کیلومتر")
    if duration:
        pieces.append(duration)
    description = "؛ ".join(pieces) + "؛ وضعیت ساعتی در طول مسیر."
    forecast = point_forecast_context(route.target_weather_point) if route.target_weather_point_id else None
    forecast_summary = None
    if forecast and forecast.temperature_c is not None and forecast.condition_label:
        forecast_summary = (
            f"{forecast.icon or ''} {forecast.condition_label}؛ حدود "
            f"{to_fa_digits(forecast.temperature_c)} درجه در نزدیک‌ترین بازهٔ مسیر."
        ).strip()
    seo_title = route.seo_title.strip()
    seo_description = route.seo_description.strip()
    seo_content = route.seo_content.strip()
    if _INTERNAL_COPY_RE.search(seo_title):
        seo_title = ""
    if _INTERNAL_COPY_RE.search(seo_description):
        seo_description = ""
    if _INTERNAL_COPY_RE.search(seo_content):
        seo_content = ""
    return {
        "title": _bounded_copy(seo_title or f"آب‌وهوای {route_subject} | هواچ", 160),
        "description": _bounded_copy(seo_description or description, 320),
        "subtitle": subtitle,
        "content": seo_content or None,
        "forecast_summary": forecast_summary,
    }
