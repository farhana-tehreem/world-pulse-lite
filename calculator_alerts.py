import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "report.txt")


def calculate_fuel_cost(
    distance_km,
    efficiency_km_per_l,
    petrol_price,
    travel_days,
    monthly_income,
    other_expenses,
):
    """
    Calculate daily and monthly fuel expenses, income share, and remaining budget.
    """
    if distance_km <= 0 or efficiency_km_per_l <= 0 or petrol_price <= 0 or travel_days <= 0:
        return None, "Distance, fuel efficiency, petrol price, and travel days must be greater than 0."

    if monthly_income < 0 or other_expenses < 0:
        return None, "Monthly income and other expenses cannot be negative."

    daily_liters = distance_km / efficiency_km_per_l
    daily_fuel_cost = daily_liters * petrol_price
    monthly_fuel_cost = daily_fuel_cost * travel_days

    if monthly_income > 0:
        income_percent = (monthly_fuel_cost / monthly_income) * 100
    else:
        income_percent = 0.0

    remaining_budget = monthly_income - other_expenses - monthly_fuel_cost

    result = {
        "daily_liters": round(daily_liters, 2),
        "daily_fuel": round(daily_fuel_cost, 2),
        "monthly_fuel": round(monthly_fuel_cost, 2),
        "income_percent": round(income_percent, 1),
        "remaining_budget": round(remaining_budget, 2),
    }
    return result, "Success"


def save_budget_history(
    calc_result,
    distance_km,
    efficiency_km_per_l,
    petrol_price,
    travel_days,
    monthly_income,
    other_expenses,
):
    """
    Append each fuel budget calculation summary to report.txt.
    """
    now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = (
        f"[{now_time}]\n"
        f"  Inputs  : Distance={distance_km} km | Mileage={efficiency_km_per_l} km/L | "
        f"Petrol={petrol_price}/L | Days={travel_days} | Income={monthly_income:,.2f} | "
        f"Other Expenses={other_expenses:,.2f}\n"
        f"  Results : Daily={calc_result['daily_liters']} L ({calc_result['daily_fuel']:,.2f}) | "
        f"Monthly Fuel={calc_result['monthly_fuel']:,.2f} ({calc_result['income_percent']}% of income) | "
        f"Remaining Budget={calc_result['remaining_budget']:,.2f}\n"
        + "-" * 64 + "\n"
    )
    try:
        with open(REPORT_FILE, "a", encoding="utf-8") as file:
            file.write(entry)
        return True
    except OSError as error:
        print(f"  [Warning] Could not save history to report.txt: {error}")
        return False


def load_budget_history():
    """
    Read all saved fuel budget calculations from report.txt.
    """
    if not os.path.exists(REPORT_FILE):
        return ""
    try:
        with open(REPORT_FILE, "r", encoding="utf-8") as file:
            return file.read().strip()
    except OSError:
        return ""


def generate_system_alerts(last_weather, last_calc):
    """
    Evaluate weather, data freshness, and budget thresholds to generate alerts.
    """
    alerts = []

    # 1. Weather and Data Freshness Alerts
    if last_weather is None:
        alerts.append("[INFO] No city weather checked yet (run Option 1 first).")
    else:
        city = last_weather.get("city", "Unknown")
        status = last_weather.get("status", "Unavailable")
        temp = last_weather.get("temperature")
        wind = last_weather.get("windspeed")

        if "Stale" in status:
            alerts.append(f"[DATA WARNING] Showing offline cached weather for {city} (Stale data).")
        elif "Unavailable" in status or status == "City Not Found":
            alerts.append(f"[DATA ERROR] Weather data for {city} is unavailable. Check your internet connection.")

        if temp is not None:
            if temp >= 38.0:
                alerts.append(f"[HEATWAVE ALERT] Extreme heat in {city} ({temp} C). Stay hydrated during travel!")
            elif temp <= 5.0:
                alerts.append(f"[COLD ALERT] Freezing conditions in {city} ({temp} C). Dress warmly!")
            else:
                alerts.append(f"[WEATHER OK] Temperature in {city} is normal ({temp} C).")

        if wind is not None and wind >= 40.0:
            alerts.append(f"[WIND ALERT] High wind speed detected in {city} ({wind} km/h).")

    # 2. Fuel and Budget Threshold Alerts
    if last_calc is None:
        alerts.append("[INFO] No fuel budget calculated yet (run Option 4 first).")
    else:
        income_pct = last_calc["income_percent"]
        remaining = last_calc["remaining_budget"]

        if remaining < 0:
            alerts.append(
                f"[BUDGET DEFICIT] Your monthly expenses exceed your income by {abs(remaining):,.2f}!"
            )
        elif income_pct >= 25.0:
            alerts.append(
                f"[HIGH FUEL BURDEN] Fuel alone consumes {income_pct}% of your income (exceeds 25% threshold)."
            )
        else:
            alerts.append(
                f"[BUDGET HEALTHY] Fuel spending is within limits ({income_pct}% of income). Remaining budget: {remaining:,.2f}"
            )

    return alerts
