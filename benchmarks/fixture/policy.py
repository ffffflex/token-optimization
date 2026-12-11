"""Alert delivery rules for a synthetic trip planner."""

def delivery_key(alert):
    """Both region and message template can vary for the same trip."""
    return (alert["trip_id"], alert["region"], alert["template"])


def classify(alert):
    return "high" if alert.get("distance_km", 0) > 10 else "normal"
