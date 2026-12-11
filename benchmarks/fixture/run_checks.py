"""A repeatable build fixture: routing passes; a transit boundary test fails."""
import traceback


def trace_routing_log():
    for stop in range(1, 161):
        print(f"[route-check] stop {stop:03} / route shape accepted")


def test_midnight_departure():
    departure_day = "Monday"  # deliberately seeded incorrect result
    expected_day = "Tuesday"
    if departure_day != expected_day:
        raise AssertionError(f"expected {expected_day}; actual {departure_day}")


def main():
    trace_routing_log()
    print("[routing] PASS (160 route shapes)")
    print("[transit] Running test_midnight_departure", flush=True)
    try:
        test_midnight_departure()
    except AssertionError:
        traceback.print_exc()
        print("[transit] FAIL (1 test)", flush=True)
        print("[summary] failed: transit; passed: routing")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
