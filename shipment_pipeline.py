import json
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).parent
RAW_JSON_FILE = BASE_DIR / "shipments_raw.json"
CSV_FILE = BASE_DIR / "shipments_cleaned.csv"
REPORT_FILE = BASE_DIR / "shipments_report.txt"


def fetch_data():
    shipments = [
        {
            "shipment_id": "SHP-1001",
            "date": "2026-03-26",
            "origin": "Casablanca Port",
            "destination": "Rabat Hub",
            "status": "delivered",
            "planned_delivery_days": 1,
            "actual_delivery_days": 1,
            "carrier": "Atlas Logistics",
            "weight_kg": 1200,
        },
        {
            "shipment_id": "SHP-1002",
            "date": "2026-03-26",
            "origin": "Tangier Port",
            "destination": "Casablanca Hub",
            "status": "delayed",
            "planned_delivery_days": 2,
            "actual_delivery_days": 4,
            "carrier": "North Cargo",
            "weight_kg": 850,
        },
        {
            "shipment_id": "SHP-1003",
            "date": "2026-03-26",
            "origin": "Agadir Warehouse",
            "destination": "Marrakesh Hub",
            "status": "in_transit",
            "planned_delivery_days": 1,
            "actual_delivery_days": 1,
            "carrier": "Sahara Freight",
            "weight_kg": 620,
        },
        {
            "shipment_id": "SHP-1004",
            "date": "2026-03-26",
            "origin": "Casablanca Port",
            "destination": "Fes Hub",
            "status": "delivered",
            "planned_delivery_days": 2,
            "actual_delivery_days": 2,
            "carrier": "Atlas Logistics",
            "weight_kg": 1420,
        },
        {
            "shipment_id": "SHP-1005",
            "date": "2026-03-26",
            "origin": "Tangier Port",
            "destination": "Rabat Hub",
            "status": "delayed",
            "planned_delivery_days": 1,
            "actual_delivery_days": 3,
            "carrier": "North Cargo",
            "weight_kg": 710,
        },
        {
            "shipment_id": "SHP-1006",
            "date": "2026-03-26",
            "origin": "Kenitra Depot",
            "destination": "Casablanca Hub",
            "status": "delivered",
            "planned_delivery_days": 1,
            "actual_delivery_days": 1,
            "carrier": "City Transport",
            "weight_kg": 530,
        },
        {
            "shipment_id": "SHP-1007",
            "date": "2026-03-26",
            "origin": "Agadir Warehouse",
            "destination": "Casablanca Hub",
            "status": "cancelled",
            "planned_delivery_days": 2,
            "actual_delivery_days": 0,
            "carrier": "Sahara Freight",
            "weight_kg": 460,
        },
    ]
    return {"shipments": shipments}


def process_data(data):
    df = pd.DataFrame(data["shipments"])
    df["date"] = pd.to_datetime(df["date"])
    df["delay_days"] = df["actual_delivery_days"] - df["planned_delivery_days"]
    return df


def clean_data(df):
    df = df.copy()
    df["status"] = df["status"].str.lower().str.strip()
    df["delay_days"] = df["delay_days"].clip(lower=0)
    return df


def calculate_metrics(df):
    delayed_shipments = df[df["status"] == "delayed"]
    delivered_shipments = df[df["status"] == "delivered"]
    in_transit_shipments = df[df["status"] == "in_transit"]
    cancelled_shipments = df[df["status"] == "cancelled"]
    on_time_deliveries = delivered_shipments[
        delivered_shipments["delay_days"] == 0
    ]

    status_counts = (
        df.groupby("status", as_index=False)["shipment_id"]
        .count()
        .rename(columns={"shipment_id": "shipment_count"})
        .sort_values("shipment_count", ascending=False)
    )

    shipments_by_destination = (
        df.groupby("destination", as_index=False)["shipment_id"]
        .count()
        .rename(columns={"shipment_id": "shipment_count"})
        .sort_values("shipment_count", ascending=False)
    )

    shipments_by_origin = (
        df.groupby("origin", as_index=False)["shipment_id"]
        .count()
        .rename(columns={"shipment_id": "shipment_count"})
        .sort_values("shipment_count", ascending=False)
    )

    carrier_delays = (
        delayed_shipments.groupby("carrier", as_index=False)["shipment_id"]
        .count()
        .rename(columns={"shipment_id": "delayed_shipments"})
        .sort_values("delayed_shipments", ascending=False)
    )

    top_delay = delayed_shipments.sort_values("delay_days", ascending=False).iloc[0]
    heaviest_shipment = df.sort_values("weight_kg", ascending=False).iloc[0]
    action_needed = df[df["status"].isin(["delayed", "cancelled"])].sort_values(
        ["status", "delay_days"], ascending=[True, False]
    )

    return {
        "total_shipments": len(df),
        "delivered_count": len(delivered_shipments),
        "delayed_count": len(delayed_shipments),
        "in_transit_count": len(in_transit_shipments),
        "cancelled_count": len(cancelled_shipments),
        "total_weight": df["weight_kg"].sum(),
        "average_delay_days": delayed_shipments["delay_days"].mean(),
        "on_time_rate": (len(on_time_deliveries) / len(df)) * 100,
        "delay_rate": (len(delayed_shipments) / len(df)) * 100,
        "delayed_weight": delayed_shipments["weight_kg"].sum(),
        "status_counts": status_counts,
        "shipments_by_destination": shipments_by_destination,
        "shipments_by_origin": shipments_by_origin,
        "carrier_delays": carrier_delays,
        "top_delay": top_delay,
        "heaviest_shipment": heaviest_shipment,
        "action_needed": action_needed,
    }


def build_report(df, metrics):
    delayed_table = metrics["carrier_delays"]
    if delayed_table.empty:
        delayed_carrier_text = "No delayed shipments by carrier."
    else:
        delayed_carrier_text = delayed_table.to_string(index=False)

    lines = []
    lines.append("Shipment Operations Pipeline Report")
    lines.append("=" * 50)
    lines.append("\nExecutive Summary")
    lines.append(
        f"- Total shipments monitored: {metrics['total_shipments']}"
    )
    lines.append(
        f"- Delivered: {metrics['delivered_count']} | Delayed: {metrics['delayed_count']} | "
        f"In transit: {metrics['in_transit_count']} | Cancelled: {metrics['cancelled_count']}"
    )
    lines.append(f"- Total shipment weight: {metrics['total_weight']} kg")
    lines.append(f"- Average delay days: {metrics['average_delay_days']:.2f}")
    lines.append(f"- On-time delivery rate: {metrics['on_time_rate']:.2f}%")
    lines.append(f"- Delay rate: {metrics['delay_rate']:.2f}%")
    lines.append(f"- Delayed shipment weight: {metrics['delayed_weight']} kg")
    lines.append(
        "- Most delayed shipment: "
        f"{metrics['top_delay']['shipment_id']} "
        f"({int(metrics['top_delay']['delay_days'])} delay days)"
    )
    lines.append(
        "- Heaviest shipment: "
        f"{metrics['heaviest_shipment']['shipment_id']} "
        f"({int(metrics['heaviest_shipment']['weight_kg'])} kg)"
    )

    lines.append("\nOperational Status Breakdown")
    lines.append(metrics["status_counts"].to_string(index=False))

    lines.append("\nDelay Risk by Carrier")
    lines.append(delayed_carrier_text)

    lines.append("\nShipment Volume by Destination")
    lines.append(metrics["shipments_by_destination"].to_string(index=False))

    lines.append("\nShipment Volume by Origin")
    lines.append(metrics["shipments_by_origin"].to_string(index=False))

    lines.append("\nAction Needed Today")
    if metrics["action_needed"].empty:
        lines.append("No delayed or cancelled shipments require attention.")
    else:
        lines.append(
            metrics["action_needed"][
                [
                    "shipment_id",
                    "origin",
                    "destination",
                    "status",
                    "carrier",
                    "delay_days",
                ]
            ].to_string(index=False)
        )

    lines.append("\nShipment Data Preview")
    lines.append(df.head().to_string(index=False))

    lines.append("\nFull Shipment Table")
    lines.append(df.to_string(index=False))
    return "\n".join(lines)


def save_outputs(raw_data, df, report):
    RAW_JSON_FILE.write_text(json.dumps(raw_data, indent=2), encoding="utf-8")
    df.to_csv(CSV_FILE, index=False)
    REPORT_FILE.write_text(report, encoding="utf-8")


def run_pipeline():
    raw_data = fetch_data()
    processed_df = process_data(raw_data)
    cleaned_df = clean_data(processed_df)
    metrics = calculate_metrics(cleaned_df)
    report = build_report(cleaned_df, metrics)
    save_outputs(raw_data, cleaned_df, report)
    return report


def main():
    report = run_pipeline()
    print(report)
    print(f"\nRaw JSON saved to: {RAW_JSON_FILE}")
    print(f"Cleaned CSV saved to: {CSV_FILE}")
    print(f"Report saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()
