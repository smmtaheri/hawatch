"""Canonical identity rules for the point graph."""

from __future__ import annotations

import re
from collections.abc import Mapping


SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
IDENTITY_IMPORTANCE = {"primary", "support"}
NAME_STATUSES = {"official", "established", "descriptive"}
PLACE_TYPES = {
    "summit",
    "city",
    "village",
    "neighborhood",
    "shelter",
    "spring",
    "pass",
    "parking",
    "waterfall",
    "lake",
    "meadow",
    "valley",
    "ridge",
    "landmark",
    "trailhead",
    "camp",
    "forest",
    "beach",
    "desert",
    "technical_point",
}

# A few catalog rows describe a primary destination in the shared
# ``weather_points`` block and therefore do not repeat the presentation
# profile's ``category_key``.  Keep the visual family derivation central so
# those rows never fall back to the neutral mark in API or catalog imports.
PLACE_TYPE_CATEGORY_KEYS = {
    "summit": "mountain",
    "ridge": "ridge",
    "volcano": "volcano",
    "waterfall": "waterfall",
    "lake": "lake",
    "meadow": "meadow",
    "valley": "valley",
    "forest": "forest",
    "desert": "desert",
    "beach": "beach",
    "city": "city",
    "village": "village",
    "neighborhood": "neighborhood",
}

# Settlements used as an access/discovery point share the catalog relationship
# rules, while retaining distinct semantic types and icons.
ACCESS_PLACE_TYPES = frozenset({"city", "village", "neighborhood"})


def category_key_for_point(category_key: object, place_type: object) -> str:
    """Return an explicit category key or derive one from the place type.

    ``category_key`` remains authoritative when present.  The fallback is
    intentionally limited to known semantic place types; unknown values stay
    empty so they continue to use the neutral artwork rather than being
    mislabelled as a mountain.
    """

    explicit = str(category_key or "").strip().casefold()
    if explicit:
        return explicit
    return PLACE_TYPE_CATEGORY_KEYS.get(str(place_type or "").strip().casefold(), "")

# Technical route waypoints are useful to the planner but rarely make useful
# standalone search results.  A catalog row may explicitly override this
# default (for example a known cable-car station or a famous shelter).
SEO_TECHNICAL_PLACE_TYPES = frozenset({"parking", "spring", "pass", "ridge", "trailhead", "technical_point"})


def seo_indexable_for_row(row: Mapping[str, object], profile: Mapping[str, object] | None = None) -> bool:
    """Resolve the catalog's SEO policy without changing runtime visibility.

    The row is the source of truth when it declares ``seo_indexable``.  New
    technical waypoints that omit the flag default to noindex; independent
    destination types keep the catalog profile's default.
    """

    explicit = row.get("seo_indexable")
    if isinstance(explicit, bool):
        return explicit
    if str(row.get("place_type") or "").strip() in SEO_TECHNICAL_PLACE_TYPES:
        return False
    return bool((profile or {}).get("seo_indexable", True))

# Catalog roles and technical classifications stay internal to the data model.
_PUBLIC_NAME_TRAILING_CLASSIFICATION_RE = re.compile(
    r"(?P<name>.+?)(?:[،؛:：—–-])\s*[^،؛:：—–-]*(?:مبدأ|مقصد|ابتدای\s+مسیر|شروع\s+مسیر|عارضه|"
    r"نقطه(?:ٔ|‌|\s)*(?:شاخص|میانی|فنی|مسیر|مبدا|مبدأ|مقصد|نماینده)|نقاط(?:\s+(?:مهم|شاخص|مسیر))?|"
    r"landmark|waypoint|trailhead)[^،؛:：—–-]*$",
    re.IGNORECASE,
)
_PUBLIC_NAME_LEADING_CLASSIFICATION_RE = re.compile(
    r"^(?:مبدأ(?:\s+(?:مسیر|پیاده‌روی|پیمایش|کوهستانی|صعود|دسترسی))?|مقصد(?:\s+مسیر)?|ابتدای\s+مسیر|شروع\s+مسیر|"
    r"عارضه(?:ٔ|‌)?(?:\s+(?:شاخص|ثبت‌شده))?|"
    r"نقطه(?:ٔ|‌|\s)*(?:شاخص|میانی|فنی|مسیر|مبدا|مبدأ|مقصد)|نقاط(?:\s+(?:مهم|شاخص|مسیر))?|landmark|waypoint|trailhead)\s*[:：—–-]?\s*",
    re.IGNORECASE,
)
_PUBLIC_ROUTE_ROLE_PREFIX_RE = re.compile(
    r"^(?:مبدأ|مبدا|مقصد)(?:\s+(?:مسیر|پیاده‌روی|پیمایش|کوهستانی|صعود|دسترسی))?\s*[:：—–-]?\s*",
    re.IGNORECASE,
)
_PUBLIC_WEATHER_PREFIX_RE = re.compile(r"^(?:پیش‌بینی\s+)?آب‌?وهوای\s*", re.IGNORECASE)
_INTERNAL_PUBLIC_CATEGORY_RE = re.compile(
    r"عارضه|نقطه|نقاط|مبدأ|مبدا|مقصد|شاخص|میانی|فنی|مسیر|\b(?:landmark|waypoint|trailhead)\b",
    re.IGNORECASE,
)


def public_point_name(value: object) -> str:
    """Return a concise display name without internal route/type annotations."""

    text = " ".join(str(value or "").split()).strip()
    if not text:
        return ""
    text = _PUBLIC_WEATHER_PREFIX_RE.sub("", text).strip()
    trailing = _PUBLIC_NAME_TRAILING_CLASSIFICATION_RE.match(text)
    if trailing:
        text = trailing.group("name").strip()
    text = _PUBLIC_NAME_LEADING_CLASSIFICATION_RE.sub("", text).strip(" ؛،,:—–-")
    return text


def public_point_display_name(point) -> str:
    """Choose the best available canonical label for a public point surface."""

    candidates = (point.page_name, point.name, point.short_label)
    for candidate in candidates:
        text = " ".join(str(candidate or "").split()).strip()
        if text and not _PUBLIC_NAME_LEADING_CLASSIFICATION_RE.match(text):
            cleaned = public_point_name(text)
            if cleaned:
                return cleaned
    for candidate in candidates:
        if candidate:
            cleaned = public_point_name(candidate)
            if cleaned:
                return cleaned
    return ""


def public_route_label(value: object) -> str:
    """Clean route labels that accidentally include a start/end role prefix."""

    text = " ".join(str(value or "").split()).strip()
    if not text:
        return ""
    if re.match(r"^مبدأ\s+مسیر\b", text, re.IGNORECASE) and "؛" in text:
        text = text.rsplit("؛", 1)[-1].strip()
    else:
        text = _PUBLIC_ROUTE_ROLE_PREFIX_RE.sub("", text).strip()
    return public_point_name(text)


def public_category_label(value: object) -> str:
    """Suppress internal graph labels while preserving real place categories."""

    text = " ".join(str(value or "").split()).strip()
    return "" if _INTERNAL_PUBLIC_CATEGORY_RE.search(text) else text


ROUTE_SLUG_MAP = {
    "touchal-darband": "tochal-darband",
    "touchal-welanjak": "tochal-velenjak",
    "touchal-kalkchal": "tochal-kolakchal",
    "touchal-shahrestanak": "tochal-shahrestanak",
    "touchal-ahar": "tochal-ahar",
    "azadkouh-kelakbala": "azadkouh-kelak-bala",
    "daryasar-asalmahaleh": "daryasar-esel-mahalleh",
}

# These are intentionally explicit where a bare/generic term would produce a
# weak standalone page. All other independent legacy slugs are normalized by
# replacing underscores with hyphens.
POINT_SLUG_MAP = {
    # Legacy primary-point spellings are normalized to the same public point
    # slug as their catalog profile. No redirect is provided; this mapping is
    # only used while importing/normalizing pre-unification rows.
    "tochal_summit": "tochal",
    "damavand_summit": "damavand",
    "azadkouh_summit": "azadkouh",
    "darabad_summit": "darabad",
    "dorfak_summit": "dorfak",
    "gahar_lake": "gahar",
    "hazar_summit": "hazar",
    "sabalan_summit": "sabalan",
    "zarrinkuh_summit": "zarrinkuh",
    "daryasar_plain": "daryasar",
    "eskelim_waterfall": "eskelim",
    "tar_lake": "tar-lake",
    "ahar": "ahar-village",
    "amiri": "amiri-tochal",
    "barfchal": "barfchal-tochal",
    "goleband": "goleband-tochal",
    "sarband": "sarband-tehran",
    "shirpala": "shirpala-tochal",
    # Previous public slugs are retained here only as input normalization for
    # old catalog/track data. This is not a URL redirect or a second page.
    "tochal-amiri-shelter": "amiri-tochal",
    "tochal-barfchal-peak": "barfchal-tochal",
    "tochal-goleband-ridge": "goleband-tochal",
    "tochal-sarband-square": "sarband-tehran",
    "tochal-shirpala-shelter": "shirpala-tochal",
    "tochal-pas-ghaleh-village": "pas-ghaleh-shemiran",
    "station_1": "tochal-station-1",
    "station_2": "tochal-station-2",
    "station_5": "tochal-station-5",
    "station_7": "tochal-station-7",
    "tochal-telecabin-station-1": "tochal-station-1",
    "tochal-telecabin-station-2": "tochal-station-2",
    "tochal-telecabin-station-5": "tochal-station-5",
    "tochal-telecabin-station-7": "tochal-station-7",
    "pas_ghaleh": "pas-ghaleh-shemiran",
    "qezqunchal_dopestan": "qezqunchal-tochal",
    "tochal-qezqunchal-peak": "qezqunchal-tochal",
    "velenjak": "tochal-velenjak-village",
    "velenjak_parking": "velenjak-parking",
    "tochal-velenjak-parking": "velenjak-parking",
    "tochal_hotel": "tochal-hotel",
    "kolakchal_camp": "kolakchal-camp",
    "tochal-kolakchal-camp": "kolakchal-camp",
    "espilat_sarlo_pass": "espilat-sarlo-pass",
    "tochal-espilat-sarlo-pass": "espilat-sarlo-pass",
    "piyazchal_pass": "piyazchal-pass",
    "tochal-piyazchal-pass": "piyazchal-pass",
    "lezoon_east": "lezoon-east",
    "tochal-lezoon-east": "lezoon-east",
    "lezoon_west": "lezoon-west",
    "tochal-lezoon-west": "lezoon-west",
    "chahar_paloon": "chahar-paloon",
    "tochal-chahar-paloon": "chahar-paloon",
    "homand_tochal": "homand-tochal",
    "tochal-homand-tochal": "homand-tochal",
    "jamshidieh_park": "jamshidieh-park",
    "tochal-jamshidieh-park": "jamshidieh-park",
    "tochal-shahrestanak-spring": "shahrestanak-spring",
    "tochal-shahrestanak-sheepfold-spring": "shahrestanak-sheepfold",
    "tochal-shahrestanak-pass": "shahrestanak-pass",
    "naseri-junction": "tochal-naseri-junction",
    "bazarek-pass": "tochal-bazarek-pass",
    "shahneshin-pass": "tochal-shahneshin-pass",
    "naseri_palace": "shahrestanak-palace",
    "shahrestanak-naseri-palace": "shahrestanak-palace",
    "shakarab": "shakarab-ahar",
    "damavand_sulfur_hill": "damavand-sulfur-hill",
    "damavand_west_5008": "damavand-west-5008",
    "damavand_western_parking": "damavand-western-parking",
    "damavand_northeast_north_join": "damavand-northeast-north-junction",
    "damavand_sang_bozorg": "damavand-sang-bozorg",
    "damavand_shelter_4000": "damavand-shelter-4000",
    "damavand_shelter_5000": "damavand-shelter-5000",
    "daryasar_spring": "daryasar-spring",
    "alamkuh_siahsang": "alamkuh-siahsang",
    "gahar_aligudarz_tapleh_trailhead": "gahar-tapleh-trailhead",
    "zarrinkuh_khosravan_start": "zarrinkuh-khosravan-village",
    "zarrinkuh_aynehvarzan_start": "zarrinkuh-aynehvarzan-parking",
    "hazar_ardikan_babzangi_ridge": "hazar-ardikan-babzangi-junction",
    "hazar_babzangi_route_junction": "hazar-ardikan-babzangi-junction",
    "dorfak_south_spring": "dorfak-jeyruni-spring",
    "dorfak_west_jeyruni_spring": "dorfak-jeyruni-spring",
}


POINT_IDENTITY_OVERRIDES: dict[str, dict[str, object]] = {
    "ahar-village": {
        "name": "روستای آهار",
        "page_name": "روستای آهار",
        "short_label": "روستای آهار",
        "place_type": "village",
        "name_status": "official",
    },
    "shakarab-ahar": {
        "name": "آبشار شکرآب",
        "page_name": "آبشار شکرآب آهار",
        "short_label": "شکرآب",
        "place_type": "landmark",
        "name_status": "established",
        "aliases": ["شکرآب آهار", "آبشار شکرآب آهار"],
    },
    "qezqunchal-tochal": {
        "name": "قلهٔ قزقون‌چال",
        "page_name": "قلهٔ قزقون‌چال توچال",
        "short_label": "قزقون‌چال",
        "place_type": "summit",
        "name_status": "established",
    },
    "homand-tochal": {
        "name": "قلهٔ هومند توچال",
        "page_name": "قلهٔ هومند توچال",
        "short_label": "هومند توچال",
        "place_type": "summit",
        "name_status": "established",
    },
    "barfchal-tochal": {
        "name": "قلهٔ برف‌چال",
        "page_name": "قلهٔ برف‌چال توچال",
        "short_label": "برف‌چال",
        "place_type": "summit",
        "name_status": "established",
    },
    "chahar-paloon": {
        "name": "قلهٔ چهارپالون",
        "page_name": "قلهٔ چهارپالون توچال",
        "short_label": "چهارپالون",
        "place_type": "summit",
        "name_status": "established",
    },
    "lezoon-east": {"name": "قلهٔ لزون شرقی", "page_name": "قلهٔ لزون شرقی توچال", "short_label": "لزون شرقی", "place_type": "summit", "name_status": "established"},
    "lezoon-west": {"name": "قلهٔ لزون غربی", "page_name": "قلهٔ لزون غربی توچال", "short_label": "لزون غربی", "place_type": "summit", "name_status": "established"},
    "goleband-tochal": {
        "name": "یال گوله‌بند توچال",
        "page_name": "یال گوله‌بند توچال",
        "short_label": "یال گوله‌بند",
        "place_type": "ridge",
        "name_status": "established",
        "aliases": ["یال کوله‌بند", "گوله‌بند", "کوله‌بند"],
    },
    "sarband-tehran": {
        "name": "میدان سربند تهران",
        "page_name": "میدان سربند تهران",
        "short_label": "سربند",
        "place_type": "trailhead",
        "name_status": "official",
    },
    "pas-ghaleh-shemiran": {
        "name": "روستای پس‌قلعه شمیران",
        "page_name": "روستای پس‌قلعه شمیران",
        "short_label": "پس‌قلعه",
        "place_type": "village",
        "name_status": "official",
    },
    "shirpala-tochal": {
        "name": "پناهگاه شیرپلا",
        "page_name": "پناهگاه شیرپلا توچال",
        "short_label": "شیرپلا",
        "place_type": "shelter",
        "name_status": "established",
    },
    "amiri-tochal": {
        "name": "جان‌پناه امیری",
        "page_name": "جان‌پناه امیری توچال",
        "short_label": "امیری",
        "place_type": "shelter",
        "name_status": "established",
    },
    "kolakchal-camp": {
        "name": "اردوگاه کلک‌چال تهران",
        "page_name": "اردوگاه کلک‌چال تهران",
        "short_label": "کلک‌چال",
        "place_type": "camp",
        "name_status": "established",
        "aliases": ["کلکچال", "کولکچال", "اردوگاه کلک‌چال"],
    },
    "shahrestanak-palace": {
        "name": "کاخ ناصری شهرستانک",
        "page_name": "کاخ ناصری شهرستانک",
        "short_label": "کاخ ناصری",
        "place_type": "landmark",
        "name_status": "official",
    },
    "shahrestanak": {
        "name": "روستای شهرستانک",
        "page_name": "روستای شهرستانک",
        "short_label": "شهرستانک",
        "place_type": "village",
        "name_status": "official",
    },
    "velenjak-parking": {
        "name": "پارکینگ توچال ولنجک",
        "page_name": "پارکینگ توچال ولنجک",
        "short_label": "پارکینگ ولنجک",
        "place_type": "parking",
        "name_status": "established",
    },
    "tochal-station-1": {"name": "ایستگاه ۱ توچال", "page_name": "ایستگاه ۱ تله‌کابین توچال", "short_label": "ایستگاه ۱", "place_type": "landmark", "name_status": "official"},
    "tochal-station-2": {"name": "ایستگاه ۲ توچال", "page_name": "ایستگاه ۲ تله‌کابین توچال", "short_label": "ایستگاه ۲", "place_type": "landmark", "name_status": "official"},
    "tochal-station-5": {"name": "ایستگاه ۵ توچال", "page_name": "ایستگاه ۵ تله‌کابین توچال", "short_label": "ایستگاه ۵", "place_type": "landmark", "name_status": "official"},
    "tochal-station-7": {"name": "ایستگاه ۷ توچال", "page_name": "ایستگاه ۷ تله‌کابین توچال", "short_label": "ایستگاه ۷", "place_type": "landmark", "name_status": "official"},
    "shahrestanak-spring": {"name": "چشمهٔ شهرستانک", "page_name": "چشمهٔ شهرستانک توچال", "short_label": "چشمهٔ شهرستانک", "place_type": "spring", "name_status": "established"},
    "shahrestanak-sheepfold": {"name": "چشمهٔ گوسفندسرا شهرستانک", "page_name": "چشمهٔ گوسفندسرا شهرستانک", "short_label": "گوسفندسرا", "place_type": "spring", "name_status": "established"},
    "shahrestanak-pass": {"name": "گردنهٔ شهرستانک", "page_name": "گردنهٔ شهرستانک توچال", "short_label": "گردنهٔ شهرستانک", "place_type": "pass", "name_status": "established"},
    "tochal-naseri-junction": {"name": "دو راهی کاخ ناصری و توچال", "page_name": "دو راهی کاخ ناصری و توچال", "short_label": "دو راهی ناصری", "place_type": "landmark", "name_status": "descriptive"},
    "tochal-bazarek-pass": {"name": "گردنهٔ بازَرک توچال", "page_name": "گردنهٔ بازَرک در مسیر توچال", "short_label": "گردنهٔ بازَرک", "place_type": "pass", "name_status": "established"},
    "tochal-shahneshin-pass": {"name": "گردنهٔ شاه‌نشین توچال", "page_name": "گردنهٔ شاه‌نشین در مسیر توچال", "short_label": "گردنهٔ شاه‌نشین", "place_type": "pass", "name_status": "established"},
    "damavand-sulfur-hill": {"name": "تپهٔ گوگردی دماوند", "page_name": "تپهٔ گوگردی دماوند", "short_label": "تپهٔ گوگردی", "place_type": "landmark", "name_status": "established"},
    "damavand-western-parking": {"name": "پارکینگ غربی دماوند", "page_name": "پارکینگ غربی دماوند", "short_label": "پارکینگ غربی", "place_type": "parking", "name_status": "established"},
    "damavand-northeast-north-junction": {"name": "دوراهی شمالی و شمال‌شرقی دماوند", "page_name": "دوراهی شمالی و شمال‌شرقی دماوند", "short_label": "دوراهی شمالی–شمال‌شرقی", "place_type": "landmark", "name_status": "descriptive"},
    "damavand-sang-bozorg": {"name": "سنگ بزرگ دماوند", "page_name": "سنگ بزرگ دماوند", "short_label": "سنگ بزرگ", "place_type": "trailhead", "name_status": "established"},
    "damavand-shelter-4000": {"name": "جان‌پناه ۴۰۰۰ دماوند", "page_name": "جان‌پناه ۴۰۰۰ دماوند", "short_label": "جان‌پناه ۴۰۰۰", "place_type": "shelter", "name_status": "established"},
    "damavand-shelter-5000": {"name": "جان‌پناه ۵۰۰۰ دماوند", "page_name": "جان‌پناه ۵۰۰۰ دماوند", "short_label": "جان‌پناه ۵۰۰۰", "place_type": "shelter", "name_status": "established"},
    "daryasar-spring": {"name": "چشمهٔ مسیر اِسِل‌محله تا دشت دریاسر", "page_name": "چشمهٔ مسیر اِسِل‌محله تا دشت دریاسر", "short_label": "چشمهٔ دریاسر", "place_type": "spring", "name_status": "descriptive"},
    "alamkuh-siahsang": {"name": "قلهٔ سیاه‌سنگ علم‌کوه", "page_name": "قلهٔ سیاه‌سنگ علم‌کوه", "short_label": "سیاه‌سنگ", "place_type": "summit", "name_status": "established"},
    "gahar-tapleh-trailhead": {"name": "تپهٔ تاپله", "page_name": "تپهٔ تاپله، ابتدای مسیر الیگودرز به دریاچهٔ گهر", "short_label": "تپهٔ تاپله", "place_type": "trailhead", "name_status": "established"},
    "hazar-ardikan-babzangi-junction": {"name": "گدار دوراهی مسیرهای اردیکان و باب‌زنگی", "page_name": "دوراهی اردیکان–باب‌زنگی در مسیر هزار", "short_label": "گدار دوراهی", "place_type": "landmark", "name_status": "established"},
    "dorfak-jeyruni-spring": {"name": "چشمهٔ جیرونی درفک", "page_name": "چشمهٔ جیرونی در مسیر درفک", "short_label": "چشمهٔ جیرونی", "place_type": "spring", "name_status": "established"},
    "zarrinkuh-khosravan-village": {"name": "روستای خسروان", "page_name": "روستای خسروان، ابتدای مسیر جنوبی زرین‌کوه", "short_label": "خسروان", "place_type": "village", "name_status": "official"},
    "zarrinkuh-aynehvarzan-parking": {"name": "پارکینگ آیینه‌ورزان", "page_name": "پارکینگ آیینه‌ورزان، ابتدای مسیر زرین‌کوه", "short_label": "آیینه‌ورزان", "place_type": "parking", "name_status": "established"},
    "kelak-bala-baladeh": {"name": "روستای کلاک بالا", "page_name": "روستای کلاک بالا بلده", "short_label": "کلاک بالا", "place_type": "village", "name_status": "official"},
    "alamkuh-tang-galu": {"name": "تنگ‌گلو علم‌کوه", "page_name": "تنگ‌گلو علم‌کوه", "short_label": "تنگ گلو", "place_type": "trailhead", "name_status": "established"},
    "kelak-camp-1": {"name": "کمپ اول کلاک", "page_name": "کمپ اول کلاک", "short_label": "کمپ اول", "place_type": "camp", "name_status": "descriptive"},
    "kelak-spring": {"name": "چشمهٔ کلاک", "page_name": "چشمهٔ کلاک در مسیر آزادکوه", "short_label": "چشمهٔ کلاک", "place_type": "spring", "name_status": "descriptive"},
    "kelak-camp-3": {"name": "کمپ سوم کلاک", "page_name": "کمپ سوم کلاک", "short_label": "کمپ سوم", "place_type": "camp", "name_status": "descriptive"},
    "choren-pass": {"name": "گردنهٔ چورن", "page_name": "گردنهٔ چورن آزادکوه", "short_label": "چورن", "place_type": "pass", "name_status": "established"},
    "nahiyeh-baladeh": {"name": "روستای ناحیه", "page_name": "روستای ناحیه بلده", "short_label": "ناحیه", "place_type": "village", "name_status": "official"},
    "nesen": {"name": "روستای نسن", "page_name": "روستای نسن", "short_label": "نسن", "place_type": "village", "name_status": "official"},
    "varangeh-rud": {"name": "روستای وارنگه‌رود", "page_name": "روستای وارنگه‌رود", "short_label": "وارنگه‌رود", "place_type": "village", "name_status": "official"},
    "sotak-pass": {"name": "گردنهٔ سوتک", "page_name": "گردنهٔ سوتک", "short_label": "سوتک", "place_type": "pass", "name_status": "established"},
    "kamankouh-lake": {"name": "دریاچهٔ کمان‌کوه", "page_name": "دریاچهٔ کمان‌کوه", "short_label": "کمان‌کوه", "place_type": "lake", "name_status": "established"},
    "shah-shahidan-gilan": {"name": "روستای شاه‌شهیدان", "page_name": "روستای شاه‌شهیدان گیلان", "short_label": "شاه‌شهیدان", "place_type": "village", "name_status": "official"},
    "dorfak-west-shirkuh": {"name": "روستای شیرکوه", "page_name": "روستای شیرکوه، ابتدای مسیر درفک", "short_label": "شیرکوه", "place_type": "village", "name_status": "official"},
    "dorfak-west-larneh": {"name": "دشت لارنه", "page_name": "دشت لارنه در مسیر شیرکوه–درفک", "short_label": "دشت لارنه", "place_type": "meadow", "name_status": "established"},
    "hazar-rayen-shelter": {"name": "پناهگاه قلهٔ هزار در مسیر راین", "page_name": "پناهگاه قلهٔ هزار در مسیر راین", "short_label": "پناهگاه هزار", "place_type": "shelter", "name_status": "established"},
    "sabalan-shabil": {"name": "شابیل", "page_name": "شابیل سبلان", "short_label": "شابیل", "place_type": "trailhead", "name_status": "official"},
    "sabalan-se-chay-goozi-trailhead": {"name": "چای‌گوزی", "page_name": "چای‌گوزی، ابتدای مسیر جنوب‌شرقی سبلان", "short_label": "چای‌گوزی", "place_type": "trailhead", "name_status": "established"},
    "sabalan-west-qartal-dashi": {"name": "سنگ قارتال‌داشی سبلان (عقاب سنگی)", "page_name": "سنگ قارتال‌داشی سبلان (عقاب سنگی)", "short_label": "سنگ قارتال‌داشی", "place_type": "landmark", "name_status": "established"},
}


def canonical_route_slug(slug: str) -> str:
    return ROUTE_SLUG_MAP.get(slug, slug)


def canonical_point_slug(slug: str, *, primary_slug: str | None = None) -> str:
    """Return the public slug for an independent point.

    All public places are points and therefore use a point URL.
    """
    if slug in POINT_SLUG_MAP:
        return POINT_SLUG_MAP[slug]
    if slug.startswith("route:"):
        _route, _primary, point = slug.split(":", 2)
        return canonical_point_slug(point, primary_slug=primary_slug)
    return slug.replace("_", "-")


def normalize_identity_text(value: str) -> str:
    text = str(value or "").strip().replace("ي", "ی").replace("ك", "ک")
    text = text.replace("\u200c", "")
    text = re.sub(r"[·•،,:؛/\\|()\[\]{}]+", " ", text)
    return re.sub(r"\s+", "", text).casefold()


def infer_place_type(slug: str, name: str) -> str:
    text = f"{slug} {name}".casefold()
    if "summit" in text or "قله" in text or "peak" in text:
        return "summit"
    if "parking" in text or "پارکینگ" in text:
        return "parking"
    if "shelter" in text or "hut" in text or "جانپناه" in text or "جان‌پناه" in text or "پناهگاه" in text:
        return "shelter"
    if "spring" in text or "چشمه" in text:
        return "spring"
    if "waterfall" in text or "آبشار" in text:
        return "waterfall"
    if "city" in text or re.search(r"(?:^|\s)شهر(?:\s|$)", text):
        return "city"
    if "neighborhood" in text or "district" in text or "محله" in text:
        return "neighborhood"
    if "village" in text or "روستا" in text:
        return "village"
    if "pass" in text or "گردنه" in text:
        return "pass"
    if "ridge" in text or "یال" in text or "خطالرأس" in text:
        return "ridge"
    if "lake" in text or "دریاچه" in text:
        return "lake"
    if "meadow" in text or "دشت" in text:
        return "meadow"
    if "camp" in text or "کمپ" in text:
        return "camp"
    return "landmark"


def metadata_for_point(
    slug: str,
    row: Mapping[str, object],
    *,
    primary_label: str = "",
    source_urls: list[str] | None = None,
    is_primary: bool = False,
) -> dict[str, object]:
    """Fill a catalog point's identity block without inventing coordinates."""
    override = dict(POINT_IDENTITY_OVERRIDES.get(slug, {}))
    name = str(override.get("name") or row.get("name") or slug)
    page_name = str(override.get("page_name") or name)
    # Catalog rows are the source of truth for semantic place type.  Falling
    # back to name inference is useful for legacy/operator rows, but must not
    # replace an explicit value (for example ``forest`` has no reliable
    # Persian name marker in every language).
    place_type = str(override.get("place_type") or row.get("place_type") or infer_place_type(slug, name))
    aliases = list(row.get("aliases") or [])
    for alias in override.get("aliases", []) or []:
        if alias not in aliases:
            aliases.append(alias)
    if is_primary:
        importance = "primary"
    else:
        importance = str(row.get("importance") or "support")
    name_status = str(override.get("name_status") or row.get("name_status") or "descriptive")
    summary = str(
        row.get("identity_summary")
        or f"{page_name}؛ در محدودهٔ {primary_label or 'مسیر ثبت‌شده'}"
    )
    return {
        "name": name,
        "page_name": page_name,
        "short_label": str(override.get("short_label") or row.get("short_label") or name),
        "place_type": place_type,
        "aliases": aliases,
        "identity_summary": summary,
        "importance": importance,
        "name_status": name_status,
        "source_urls": list(row.get("source_urls") or source_urls or []),
    }
