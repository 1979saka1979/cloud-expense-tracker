"""Print last month's AWS cost, grouped by service."""
from datetime import date

import boto3


def last_month_range(today=None):
    """Return (start, end) ISO dates covering the previous calendar month."""
    today = today or date.today()
    end = today.replace(day=1)
    if end.month == 1:
        start = end.replace(year=end.year - 1, month=12)
    else:
        start = end.replace(month=end.month - 1)
    return start.isoformat(), end.isoformat()


def get_costs_by_service(start, end):
    """Ask Cost Explorer for spend per service; return {service: dollars}."""
    ce = boto3.client("ce")
    response = ce.get_cost_and_usage(
        TimePeriod={"Start": start, "End": end},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )
    groups = response["ResultsByTime"][0]["Groups"]
    return {
        group["Keys"][0]: float(group["Metrics"]["UnblendedCost"]["Amount"])
        for group in groups
    }


def main():
    start, end = last_month_range()
    costs = get_costs_by_service(start, end)
    nonzero = {name: amount for name, amount in costs.items() if amount > 0}

    print(f"AWS cost by service: {start} to {end}")
    for name, amount in sorted(nonzero.items(), key=lambda item: item[1], reverse=True):
        print(f"{name:<40} ${amount:8.4f}")
    print(f"{'Total':<40} ${sum(nonzero.values()):8.4f}")


if __name__ == "__main__":
    main()
