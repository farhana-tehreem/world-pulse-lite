COUNTRIES_DB = {
    "pk": {
        "code": "PK",
        "name": "Pakistan",
        "capital": "Islamabad",
        "region": "South Asia",
        "currency": "PKR",
        "population": "241.5 Million",
        "gdp": "$374 Billion",
        "inflation": "11.8%",
    },
    "ae": {
        "code": "AE",
        "name": "United Arab Emirates",
        "capital": "Abu Dhabi",
        "region": "Middle East",
        "currency": "AED",
        "population": "10.2 Million",
        "gdp": "$509 Billion",
        "inflation": "2.1%",
    },
    "sa": {
        "code": "SA",
        "name": "Saudi Arabia",
        "capital": "Riyadh",
        "region": "Middle East",
        "currency": "SAR",
        "population": "36.9 Million",
        "gdp": "$1.06 Trillion",
        "inflation": "1.7%",
    },
    "uk": {
        "code": "UK",
        "name": "United Kingdom",
        "capital": "London",
        "region": "Europe",
        "currency": "GBP",
        "population": "67.7 Million",
        "gdp": "$3.34 Trillion",
        "inflation": "2.6%",
    },
    "us": {
        "code": "US",
        "name": "United States",
        "capital": "Washington, D.C.",
        "region": "North America",
        "currency": "USD",
        "population": "334.9 Million",
        "gdp": "$27.36 Trillion",
        "inflation": "3.1%",
    },
    "jp": {
        "code": "JP",
        "name": "Japan",
        "capital": "Tokyo",
        "region": "East Asia",
        "currency": "JPY",
        "population": "124.5 Million",
        "gdp": "$4.21 Trillion",
        "inflation": "2.5%",
    },
    "tr": {
        "code": "TR",
        "name": "Turkey",
        "capital": "Ankara",
        "region": "Eurasia",
        "currency": "TRY",
        "population": "85.3 Million",
        "gdp": "$1.11 Trillion",
        "inflation": "48.5%",
    },
    "de": {
        "code": "DE",
        "name": "Germany",
        "capital": "Berlin",
        "region": "Europe",
        "currency": "EUR",
        "population": "84.4 Million",
        "gdp": "$4.46 Trillion",
        "inflation": "2.4%",
    },
}


def get_available_codes_text():
    """Return a formatted string of all available country codes and names."""
    items = []
    for code, info in COUNTRIES_DB.items():
        items.append(f"{info['code']} ({info['name']})")
    return ", ".join(items)


def search_countries(query):
    """Search countries by code, name, capital, or region."""
    clean_query = query.strip().lower()
    if not clean_query:
        return list(COUNTRIES_DB.values())

    matches = []
    for code, info in COUNTRIES_DB.items():
        if (
            clean_query == code
            or clean_query in info["name"].lower()
            or clean_query in info["region"].lower()
            or clean_query in info["capital"].lower()
        ):
            matches.append(info)
    return matches


def validate_and_get_comparison(raw_codes):
    """
    Validate 2 to 3 unique country codes and return their records.
    Returns: (is_valid, error_message_or_country_list)
    """
    parts = raw_codes.split(",")
    cleaned_codes = []

    for item in parts:
        code = item.strip().lower()
        if code:
            cleaned_codes.append(code)

    # Validation 1: Must select between 2 and 3 countries
    if len(cleaned_codes) < 2 or len(cleaned_codes) > 3:
        return False, "Error: Please enter 2 or 3 country codes separated by commas (e.g., PK, AE, UK)."

    # Validation 2: Prevent duplicate selections
    if len(set(cleaned_codes)) != len(cleaned_codes):
        return False, "Error: Duplicate country codes are not allowed. Please enter unique countries."

    # Validation 3: Ensure every code exists in the database
    selected_countries = []
    for code in cleaned_codes:
        if code not in COUNTRIES_DB:
            return False, f"Error: '{code.upper()}' is not in the database. Available: {get_available_codes_text()}"
        selected_countries.append(COUNTRIES_DB[code])

    return True, selected_countries
