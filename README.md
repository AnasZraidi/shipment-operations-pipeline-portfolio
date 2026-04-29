# Shipment Operations Pipeline

## What this does

This project simulates a shipment operations pipeline for a logistics business.
It loads shipment data, processes it, cleans it, calculates key operational metrics,
and saves the results as structured output files.

## Steps

1. Load shipment data
2. Convert data to a pandas DataFrame
3. Clean and standardize fields
4. Calculate shipment KPIs
5. Generate an operations report
6. Save raw data, cleaned data, and report files

## Tech used

- Python
- pandas
- JSON

## Files

- `shipment_pipeline.py`: main pipeline script
- `shipments_raw.json`: raw shipment data
- `shipments_cleaned.csv`: cleaned shipment table
- `shipments_report.txt`: manager-friendly operations report

## Result

This project turns raw shipment data into a readable operational report with:

- delivery and delay counts
- on-time delivery rate
- delay risk by carrier
- shipment volume by origin and destination
- action-needed exceptions

## How to run

```powershell
py "C:\Users\HP\OneDrive\Documents\New project\api_pipeline\day6_logistics_pipeline\shipment_pipeline.py"
```

## Why this matters

This is a simple example of how companies monitor logistics operations:
collect data, clean it, calculate business metrics, and present decision-ready output.
