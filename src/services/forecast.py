import math
import pandas as pd


def forecast_weekly(row) -> float:
    weekly = (0.1 * row["per3"] + 0.2 * row["per2"] + 0.3 * row["per1"] + 0.4 * row["last"])
    return 0.65 * weekly + 0.35 * row["vta_media"]


def suggest_order(row, lead_time_days: float, safety_stock_days: float) -> int:
    """lead_time_days y safety_stock_days en días; se convierten a semanas para cálculo."""
    weeks = lead_time_days / 7.0
    fc = forecast_weekly(row)
    available = row["stock"] + row["transit"]
    target = fc * weeks + safety_stock_days
    return max(0, int(math.ceil(target - available)))


def add_forecast_and_suggested(df: pd.DataFrame, lead_days: float, safety_days: float) -> pd.DataFrame:
    out = df.copy()
    weekly_weighted = (0.1 * out["per3"] + 0.2 * out["per2"] + 0.3 * out["per1"] + 0.4 * out["last"])
    out["forecast"] = 0.65 * weekly_weighted + 0.35 * out["vta_media"]
    weeks = float(lead_days) / 7.0
    target = out["forecast"] * weeks + float(safety_days)
    available = out["stock"] + out["transit"]
    out["suggested"] = (target - available).clip(lower=0).apply(math.ceil).astype(int)
    return out
