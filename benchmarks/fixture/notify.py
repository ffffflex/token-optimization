"""Prepare outgoing alerts before handing them to the transport."""
from policy import classify, delivery_key


def prepare_alerts(alerts):
    seen = set()
    output = []
    for alert in alerts:
        key = delivery_key(alert)
        if key in seen:
            continue
        seen.add(key)
        output.append({**alert, "priority": classify(alert)})
    return output


def flush_alerts(transport, alerts):
    for message in prepare_alerts(alerts):
        transport(message)
