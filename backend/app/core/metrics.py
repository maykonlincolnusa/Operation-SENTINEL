from prometheus_client import Counter, Histogram


EVENTS_RECEIVED = Counter(
    "sentinel_events_received_total",
    "Total operational events received by Operation SENTINEL.",
    ["severity", "service"],
)

ALERTS_CREATED = Counter(
    "sentinel_alerts_created_total",
    "Total alerts created by Operation SENTINEL.",
    ["severity", "service"],
)

AI_CLASSIFICATION_SECONDS = Histogram(
    "sentinel_ai_classification_seconds",
    "Time spent classifying operational events.",
)
