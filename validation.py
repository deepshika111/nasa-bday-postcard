from datetime import date, datetime

APOD_START_DATE = date(1995, 6, 16)


def parse_birthday(birthday):
    birthday_date = datetime.strptime(birthday, "%Y-%m-%d").date()

    if birthday_date > date.today():
        raise ValueError("Birthday cannot be in the future.")

    return birthday_date


def get_apod_date(birthday: date) -> date:
    """Return the APOD date corresponding to the user's birthday."""
    year = APOD_START_DATE.year  # making it global caused unbound issues
    if birthday >= APOD_START_DATE:
        return birthday
    while True:
        try:
            candidate = birthday.replace(year=year)
        except ValueError:
            year += 1
            continue

        if candidate >= APOD_START_DATE:
            return candidate
        year += 1


def validate_birthday(birthday: str) -> date:
    """Validate the user's birthday."""

    birthday_date = parse_birthday(birthday)

    return get_apod_date(birthday_date)


# if __name__ == "__main__":
# birthday = input("Enter your birthday (YYYY-MM-DD): ")
# apod_date = validate_birthday(birthday)
# print(f"APOD date: {apod_date.isoformat()}")
