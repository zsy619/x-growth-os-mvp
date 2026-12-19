from __future__ import annotations

CONTENT_STATUSES = (
    "DRAFTED",
    "REVIEW_REQUIRED",
    "NEEDS_REVISION",
    "APPROVED",
    "PUBLISHED",
    "REJECTED",
)
INITIAL_CONTENT_STATUSES = ("DRAFTED", "REVIEW_REQUIRED")
CONTENT_STATUS_TRANSITIONS: dict[str, frozenset[str]] = {
    "DRAFTED": frozenset({"REVIEW_REQUIRED", "REJECTED"}),
    "REVIEW_REQUIRED": frozenset({"APPROVED", "NEEDS_REVISION", "REJECTED"}),
    "NEEDS_REVISION": frozenset({"REVIEW_REQUIRED", "REJECTED"}),
    "APPROVED": frozenset({"PUBLISHED"}),
    "PUBLISHED": frozenset(),
    "REJECTED": frozenset(),
}
CONTENT_TYPES = ("SHORT_POST", "THREAD", "PROJECT_CARD", "WEEKLY_DIGEST")
CONTENT_LANGUAGES = ("zh", "en")
ASSET_TYPES = ("IMAGE", "INFOGRAPHIC", "THUMBNAIL", "OTHER")
PUBLICATION_DATA_SOURCES = ("MANUAL", "OFFICIAL_API", "CSV_IMPORT")


def can_transition(current: str, target: str) -> bool:
    if current == target:
        return True
    return target in CONTENT_STATUS_TRANSITIONS.get(current, frozenset())
