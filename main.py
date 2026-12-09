from calculator_alerts import (
    calculate_fuel_cost,
    generate_system_alerts,
    load_budget_history,
    save_budget_history,
)
from countries import (
    get_available_codes_text,
    search_countries,
    validate_and_get_comparison,
)
from weather_cache import fetch_city_weather, load_cache


def print_banner():
    print("\n" + "=" * 64)
    print("        WORLD PULSE LITE - SMART COUNTRY & TRAVEL CONSOLE")
    print("=" * 64)


def get_non_empty_text(prompt):
    """Prevent empty text inputs."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("  [!] Input cannot be empty. Please try again.")


def get_positive_float(prompt):
    """Prompt until the user enters a decimal number greater than 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value > 0:
                return value
            print("  [!] Value must be greater than 0.")
        except ValueError:
            print("  [!] Invalid input. Please enter a valid number (e.g., 25 or 14.5).")


def get_non_negative_float(prompt):
    """Prompt until the user enters a number greater than or equal to 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value >= 0:
                return value
            print("  [!] Value cannot be negative.")
        except ValueError:
            print("  [!] Invalid input. Please enter a valid number.")


def get_positive_int(prompt):
    """Prompt until the user enters a whole integer greater than 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value > 0:
                return value
            print("  [!] Please enter a whole number of at least 1.")
        except ValueError:
            print("  [!] Invalid input. Please enter a whole number (e.g., 22).")


def handle_weather_screen(session_state):
    print("\n--- [1] LIVE CITY WEATHER & OFFLINE CACHE ---")
    city = get_non_empty_text("Enter city name (e.g., Rawalpindi, London, Tokyo): ")
    print("Fetching weather data...")

    weather = fetch_city_weather(city)
    session_state["last_weather"] = weather

    print("\n" + "-" * 50)
    print(f"City / Country : {weather['city']}, {weather['country']}")
    print(f"Data Status    : {weather['status']}")
    if weather["temperature"] is not None:
        print(f"Temperature    : {weather['temperature']} C")
        print(f"Wind Speed     : {weather['windspeed']} km/h")
    else:
        print("Temperature    : Unavailable")
        print("Wind Speed     : Unavailable")
    print(f"Last Updated   : {weather['timestamp']}")
    print("-" * 50)


def handle_country_search():
    print("\n--- [2] COUNTRY PROFILE SEARCH ---")
    print(f"Available Codes: {get_available_codes_text()}")
    query = input("Enter country name, code, or region (or press Enter to view all): ")

    matches = search_countries(query)
    if not matches:
        print(f"\n  [!] No countries found matching '{query}'.")
        return

    print(f"\nFound {len(matches)} matching country/countries:")
    for country in matches:
        print("-" * 50)
        print(f"Name       : {country['name']} ({country['code']})")
        print(f"Capital    : {country['capital']} | Region: {country['region']}")
        print(f"Currency   : {country['currency']} | Population: {country['population']}")
        print(f"GDP        : {country['gdp']} | Inflation: {country['inflation']}")
    print("-" * 50)


def handle_country_compare():
    print("\n--- [3] COMPARE COUNTRIES (2 TO 3 COUNTRIES) ---")
    print(f"Available Codes: {get_available_codes_text()}")
    raw_codes = get_non_empty_text("Enter 2 or 3 country codes separated by commas (e.g., PK, AE, UK): ")

    is_valid, result = validate_and_get_comparison(raw_codes)
    if not is_valid:
        print(f"\n  [!] {result}")
        return

    print("\n" + "=" * 70)
    header = f"{'Indicator':<16}"
    for c in result:
        header += f" | {c['name']:<15}"
    print(header)
    print("=" * 70)

    fields = [
        ("Code", "code"),
        ("Capital", "capital"),
        ("Currency", "currency"),
        ("Population", "population"),
        ("GDP", "gdp"),
        ("Inflation", "inflation"),
    ]

    for label, key in fields:
        row = f"{label:<16}"
        for c in result:
            row += f" | {str(c[key]):<15}"
        print(row)
    print("=" * 70)


def handle_fuel_calculator(session_state):
    print("\n--- [4] DAILY COMMUTE & FUEL BUDGET CALCULATOR ---")
    distance = get_positive_float("Daily travel distance (in km, e.g., 40): ")
    efficiency = get_positive_float("Vehicle fuel efficiency (km per Liter, e.g., 15): ")
    petrol_price = get_positive_float("Petrol price per Liter (e.g., 265): ")
    days = get_positive_int("Travel days per month (e.g., 22): ")
    income = get_non_negative_float("Total monthly income (e.g., 100000): ")
    expenses = get_non_negative_float("Other monthly expenses (e.g., 45000): ")

    calc_result, message = calculate_fuel_cost(
        distance, efficiency, petrol_price, days, income, expenses
    )

    if calc_result is None:
        print(f"\n  [!] Error: {message}")
        return

    session_state["last_calc"] = calc_result

    print("\n" + "-" * 50)
    print(f"Daily Fuel Needed      : {calc_result['daily_liters']} Liters")
    print(f"Daily Fuel Cost        : {calc_result['daily_fuel']:,.2f}")
    print(f"Monthly Fuel Cost      : {calc_result['monthly_fuel']:,.2f}")
    print(f"Fuel Share of Income   : {calc_result['income_percent']}%")
    print(f"Remaining Budget       : {calc_result['remaining_budget']:,.2f}")
    print("-" * 50)

    if save_budget_history(
        calc_result, distance, efficiency, petrol_price, days, income, expenses
    ):
        print("  [Saved] Calculation added to report.txt")


def handle_alerts(session_state):
    print("\n--- [5] SMART SYSTEM & THRESHOLD ALERTS ---")
    alerts = generate_system_alerts(
        session_state["last_weather"], session_state["last_calc"]
    )
    print("-" * 64)
    for item in alerts:
        print(f" * {item}")
    print("-" * 64)


def handle_view_cache():
    print("\n--- [6] SAVED OFFLINE CACHE (cache.json) ---")
    cache = load_cache()
    if not cache:
        print("  Cache is currently empty. Use Option 1 to fetch city weather first.")
        return

    print(f"Offline cache contains {len(cache)} saved city/cities:")
    for key, info in cache.items():
        print(
            f" - {info['city']}, {info['country']}: {info['temperature']} C | "
            f"Wind: {info['windspeed']} km/h (Saved: {info['timestamp']})"
        )


def handle_view_history():
    print("\n--- [7] SAVED BUDGET HISTORY (report.txt) ---")
    history = load_budget_history()
    if not history:
        print("  No saved budget history yet. Run Option 4 first.")
        return
    print(history)


def main():
    session_state = {
        "last_weather": None,
        "last_calc": None,
    }

    while True:
        print_banner()
        print("1. Check Live City Weather (with Offline Cache)")
        print("2. Search Country Profile")
        print("3. Compare Countries (2 to 3 Countries)")
        print("4. Daily Commute & Fuel Budget Calculator")
        print("5. View Smart Alerts (Weather + Budget + Data Status)")
        print("6. View Saved Offline Cache (cache.json)")
        print("7. View Saved Budget History (report.txt)")
        print("0. Exit Program")
        print("-" * 64)

        choice = input("Enter your choice (0-7): ").strip()

        if choice == "1":
            handle_weather_screen(session_state)
        elif choice == "2":
            handle_country_search()
        elif choice == "3":
            handle_country_compare()
        elif choice == "4":
            handle_fuel_calculator(session_state)
        elif choice == "5":
            handle_alerts(session_state)
        elif choice == "6":
            handle_view_cache()
        elif choice == "7":
            handle_view_history()
        elif choice == "0":
            print("\nGoodbye! Exiting World Pulse Lite.")
            break
        else:
            print("\n  [!] Invalid choice! Please enter a number between 0 and 7.")


if __name__ == "__main__":
    main()
