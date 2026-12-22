
from validation import validate_birthday
from apod import fetch_apod_data, build_apod_url


def main():
    print("🌌 NASA Birthday Space Postcard")
    print("--------------------------------")

    birthday = input(
        "Enter your birthday (YYYY-MM-DD): "
    )

    # Step 1: Validate the birthday
    try:
        apod_date = validate_birthday(birthday)

    except ValueError as error:
        print(f"Error: {error}")
        return

    print(f"\nYour NASA APOD date is: {apod_date}")

    # Step 2: Fetch NASA APOD data
    try:
        
        apod_data = fetch_apod_data(apod_date)

        
        print("DEBUG:", type(apod_data))
        print("DEBUG:", apod_data)

        print("\nNASA Birthday Space Postcard")
        print("--------------------------------")

        print("Title:", apod_data["title"])
        print("Date:", apod_data["date"])
        print("Media Type:", apod_data["media_type"])

    except ValueError as error:
        print(f"Error fetching APOD data: {error}")


if __name__ == "__main__":
    main()
