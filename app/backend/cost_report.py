"""AWS cost report: last month's spend grouped by service."""
import argparse
import json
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


def summarise(costs):
    """Drop zero-cost services, sort largest first, and add a total."""
    services = [
        {"service": name, "amount": round(amount, 6)}
        for name, amount in costs.items()
        if amount > 0
    ]
    services.sort(key=lambda item: item["amount"], reverse=True)
    total = round(sum(item["amount"] for item in services), 6)
    return {"services": services, "total": total}


def format_text(start, end, summary):
    """Turn a summary into the readable table printed in the terminal."""
    lines = [f"AWS cost by service: {start} to {end}"]
    for item in summary["services"]:
        lines.append(f"{item['service']:<40} ${item['amount']:8.4f}")
    lines.append(f"{'Total':<40} ${summary['total']:8.4f}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()

    start, end = last_month_range()
    summary = summarise(get_costs_by_service(start, end))

    if args.json:
        print(json.dumps({"start": start, "end": end, **summary}, indent=2))
    else:
        print(format_text(start, end, summary))


if __name__ == "__main__":
    main()
