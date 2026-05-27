from WorldExplorer.config import (
    COUNTRY_NAME,
    BUDGET_OPTIONS,
    TRAVEL_PERIOD_OPTIONS,
    INTEREST_OPTIONS,
    TRAVEL_COMPANY_OPTIONS,
    MOBILITY_OPTIONS,
)


def display_options(options):
    """Print a numbered list of options."""
    for index, option in enumerate(options, start=1):
        print(f"{index}. {option}")


def ask_single_choice(question, options):
    """Ask the user to choose one option from a list."""
    while True:
        print(f"\n{question}")
        display_options(options)

        user_input = input("Enter the number of your choice: ").strip()

        if user_input.isdigit():
            choice = int(user_input)

            if 1 <= choice <= len(options):
                return options[choice - 1]

        print(f"Invalid choice. Please enter a number between 1 and {len(options)}.")


def ask_multiple_choices(question, options):
    """Ask the user to choose one or more options from a list."""
    while True:
        print(f"\n{question}")
        display_options(options)

        user_input = input("Enter one or more numbers separated by commas: ").strip()

        if not user_input:
            print("Please enter at least one choice.")
            continue

        choices = [item.strip() for item in user_input.split(",")]

        if not all(choice.isdigit() for choice in choices):
            print("Invalid input. Use numbers separated by commas.")
            continue

        choice_numbers = [int(choice) for choice in choices]

        if all(1 <= number <= len(options) for number in choice_numbers):
            selected_options = []

            for number in choice_numbers:
                option = options[number - 1]

                if option not in selected_options:
                    selected_options.append(option)

            return selected_options

        print(f"Invalid choice. Please enter numbers between 1 and {len(options)}.")


def ask_positive_integer(question):
    """Ask the user for a positive whole number."""
    while True:
        user_input = input(f"\n{question} ").strip()

        if user_input.isdigit() and int(user_input) > 0:
            return int(user_input)

        print("Invalid input. Please enter a positive whole number.")


def traveller_profile():
    """Interactively collect and validate a traveller profile."""
    print("=" * 50)
    print(f"WorldExplorer {COUNTRY_NAME}")
    print("Create your traveller profile")
    print("=" * 50)

    profile = {
        "country": COUNTRY_NAME,
        "budget": ask_single_choice("Choose your budget level:", BUDGET_OPTIONS),
        "travel_period": ask_single_choice(
            "Choose your preferred travel period:",
            TRAVEL_PERIOD_OPTIONS,
        ),
        "travel_days": ask_positive_integer("How many days do you plan to travel?"),
        "interests": ask_multiple_choices(
            "Choose your travel interests:",
            INTEREST_OPTIONS,
        ),
        "travel_company": ask_single_choice(
            "Who are you travelling with?",
            TRAVEL_COMPANY_OPTIONS,
        ),
        "mobility": ask_single_choice(
            "How do you want to move around?",
            MOBILITY_OPTIONS,
        ),
    }

    print("\nTraveller profile created successfully.")
    print("\nYour profile:")

    for key, value in profile.items():
        print(f"- {key}: {value}")

    return profile