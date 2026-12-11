"""Retry policy used by the synthetic trip planner."""

def retry_after(base_seconds, attempt, maximum):
    """Use attempt 1 for the initial delay, then double before capping."""
    return min(maximum, base_seconds * 2 ** attempt)
