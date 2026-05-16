import json
from datetime import date

DATA_FILE = "fridge_data.json"


class FoodItem:
    """
    This class represents one food item in the fridge.
    Each food item has a name, category, quantity, and expiry date.
    """

    def __init__(self, name, category, quantity, expiry_date):
        self.name = name
        self.category = category
        self.quantity = quantity
        self.expiry_date = expiry_date

    def days_until_expiry(self):
        """
        Calculate how many days are left before the food expires.
        A negative number means the food has already expired.
        """
        expiry = date.fromisoformat(self.expiry_date)
        today = date.today()
        return (expiry - today).days

    def to_dictionary(self):
        """
        Convert the FoodItem object into a dictionary.
        This is needed for saving data into a JSON file.
        """
        return {
            "name": self.name,
            "category": self.category,
            "quantity": self.quantity,
            "expiry_date": self.expiry_date
        }

    @staticmethod
    def from_dictionary(data):
        """
        Convert dictionary data back into a FoodItem object.
        This is needed when loading saved data from a JSON file.
        """
        return FoodItem(
            data["name"],
            data["category"],
            data["quantity"],
            data["expiry_date"]
        )


def load_food_items():
    """
    Load food items from the JSON file.
    If the file does not exist, return an empty list.
    """
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)

        food_items = []
        for item in data:
            food_items.append(FoodItem.from_dictionary(item))

        return food_items

    except FileNotFoundError:
        return []

    except json.JSONDecodeError:
        print("Warning: The data file is broken. Starting with an empty fridge.")
        return []


def save_food_items(food_items):
    """
    Save all food items into the JSON file.
    """
    data = []

    for item in food_items:
        data.append(item.to_dictionary())

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def get_valid_date():
    """
    Ask the user to enter a valid date in YYYY-MM-DD format.
    Keep asking until the input is valid.
    """
    while True:
        expiry_date = input("Enter expiry date (YYYY-MM-DD): ").strip()

        try:
            date.fromisoformat(expiry_date)
            return expiry_date

        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD, for example 2026-05-24.")


def add_food_item(food_items):
    """
    Add a new food item to the fridge.
    """
    print("\n--- Add Food Item ---")

    name = input("Enter food name: ").strip().lower()
    category = input("Enter category, for example dairy, fruit, vegetable, meat: ").strip().lower()
    quantity = input("Enter quantity, for example 1 bottle, 6 eggs, 3 pieces: ").strip()
    expiry_date = get_valid_date()

    new_item = FoodItem(name, category, quantity, expiry_date)
    food_items.append(new_item)

    save_food_items(food_items)

    print(f"{name} has been added to your fridge.")


def view_all_food_items(food_items):
    """
    Display all food items currently stored in the fridge.
    """
    print("\n--- Current Fridge Items ---")

    if len(food_items) == 0:
        print("Your fridge is empty.")
        return

    for index, item in enumerate(food_items, start=1):
        days_left = item.days_until_expiry()

        if days_left > 1:
            status = f"expires in {days_left} days"
        elif days_left == 1:
            status = "expires tomorrow"
        elif days_left == 0:
            status = "expires today"
        elif days_left == -1:
            status = "expired 1 day ago"
        else:
            status = f"expired {-days_left} days ago"

        print(f"{index}. {item.name} | {item.category} | {item.quantity} | {item.expiry_date} | {status}")


def check_expiring_soon(food_items):
    """
    Display food items that will expire within the next 3 days.
    """
    print("\n--- Food Expiring Soon ---")

    found = False

    for item in food_items:
        days_left = item.days_until_expiry()

        if 0 <= days_left <= 3:
            found = True

            if days_left == 0:
                print(f"{item.name} expires today.")
            elif days_left == 1:
                print(f"{item.name} will expire tomorrow.")
            else:
                print(f"{item.name} will expire in {days_left} days.")

    if not found:
        print("No food is expiring within the next 3 days.")


def check_expired_food(food_items):
    """
    Display food items that have already expired.
    """
    print("\n--- Expired Food ---")

    found = False

    for item in food_items:
        days_left = item.days_until_expiry()

        if days_left < 0:
            found = True

            if days_left == -1:
                print(f"{item.name} expired 1 day ago.")
            else:
                print(f"{item.name} expired {-days_left} days ago.")

    if not found:
        print("No expired food found.")


def recommend_meals(food_items):
    """
    Recommend simple meals based on available ingredients.
    The program gives priority to recipes that use food expiring soon.
    Expired food is not used for meal recommendations.
    """
    print("\n--- Smart Meal Recommendations ---")

    if len(food_items) == 0:
        print("Your fridge is empty. Add some food items first.")
        return

    recipes = {
        "Tomato Egg Rice": ["tomato", "egg", "rice"],
        "Egg Fried Rice": ["egg", "rice"],
        "Tomato Rice Bowl": ["tomato", "rice"],
        "Banana Smoothie": ["banana", "milk"],
        "Chicken Salad": ["chicken", "lettuce", "tomato"],
        "Fried Rice": ["rice", "egg", "carrot"],
        "Vegetable Soup": ["potato", "carrot", "onion"],
        "Cheese Sandwich": ["bread", "cheese"],
        "Tuna Pasta": ["tuna", "pasta"],
        "Omelette": ["egg", "milk", "cheese"],
        "Fruit Yogurt Bowl": ["banana", "yogurt"],
        "Potato Egg Bowl": ["potato", "egg"],
        "Tomato Omelette": ["tomato", "egg"],
        "Rice and Egg Bowl": ["rice", "egg"],
        "Simple Tomato Salad": ["tomato", "lettuce"]
    }

    available_foods = set()
    expiring_soon_foods = set()

    for item in food_items:
        days_left = item.days_until_expiry()

        # Only food that has not expired can be used for meal recommendations.
        if days_left >= 0:
            available_foods.add(item.name)

        # Food expiring within 3 days is prioritised.
        if 0 <= days_left <= 3:
            expiring_soon_foods.add(item.name)

    full_matches = []
    partial_matches = []

    for recipe_name, ingredients in recipes.items():
        ingredients_set = set(ingredients)
        matched_ingredients = ingredients_set.intersection(available_foods)
        missing_ingredients = ingredients_set.difference(available_foods)
        expiring_used = ingredients_set.intersection(expiring_soon_foods)

        if len(missing_ingredients) == 0:
            priority_score = len(expiring_used)
            full_matches.append((recipe_name, priority_score, list(expiring_used)))

        elif len(matched_ingredients) >= 2:
            partial_matches.append((recipe_name, list(missing_ingredients)))

    full_matches.sort(key=lambda recipe: recipe[1], reverse=True)

    if len(full_matches) > 0:
        print("You can make:")

        for recipe_name, priority_score, expiring_used in full_matches:
            print(f"- {recipe_name}")

            if priority_score > 0:
                expiring_text = ", ".join(expiring_used)
                print(f"  Reason: This recipe uses food expiring soon: {expiring_text}.")
            else:
                print("  Reason: You already have all required ingredients.")

    elif len(partial_matches) > 0:
        print("You almost have enough ingredients for:")

        for recipe, missing in partial_matches:
            missing_text = ", ".join(missing)
            print(f"- {recipe}, but you are missing: {missing_text}")

    else:
        print("No recipe match found. Try adding more common ingredients such as egg, rice, tomato, milk, or bread.")


def remove_food_item(food_items):
    """
    Remove a food item from the fridge.
    """
    print("\n--- Remove Food Item ---")

    if len(food_items) == 0:
        print("Your fridge is empty.")
        return

    view_all_food_items(food_items)

    try:
        choice = int(input("Enter the number of the food item to remove: "))

        if 1 <= choice <= len(food_items):
            removed_item = food_items.pop(choice - 1)
            save_food_items(food_items)
            print(f"{removed_item.name} has been removed from your fridge.")
        else:
            print("Invalid number. Please choose a number from the list.")

    except ValueError:
        print("Invalid input. Please enter a number.")


def view_fridge_summary(food_items):
    """
    Display a summary report of the fridge.
    This helps the user understand the food waste risk level.
    """
    print("\n--- Fridge Summary Report ---")

    if len(food_items) == 0:
        print("Your fridge is empty.")
        print("Food waste risk level: Low")
        print("Advice: Add food items to start tracking your fridge.")
        return

    total_items = len(food_items)
    expired_count = 0
    expiring_soon_count = 0
    safe_count = 0

    urgent_foods = []

    for item in food_items:
        days_left = item.days_until_expiry()

        if days_left < 0:
            expired_count += 1
            urgent_foods.append(item.name)
        elif 0 <= days_left <= 3:
            expiring_soon_count += 1
            urgent_foods.append(item.name)
        else:
            safe_count += 1

    print(f"Total food items: {total_items}")
    print(f"Expired items: {expired_count}")
    print(f"Expiring soon items: {expiring_soon_count}")
    print(f"Safe items: {safe_count}")

    if expired_count > 0:
        risk_level = "High"
    elif expiring_soon_count >= 2:
        risk_level = "Medium"
    elif expiring_soon_count == 1:
        risk_level = "Low to Medium"
    else:
        risk_level = "Low"

    print(f"Food waste risk level: {risk_level}")

    if len(urgent_foods) > 0:
        urgent_text = ", ".join(urgent_foods)
        print(f"Advice: Use or remove these items first: {urgent_text}.")
    else:
        print("Advice: Your fridge looks well managed. No urgent food waste risk found.")


def display_menu():
    """
    Display the main menu.
    """
    print("\n===== FridgeMate =====")
    print("1. Add food item")
    print("2. View all food items")
    print("3. Check food expiring soon")
    print("4. Check expired food")
    print("5. Recommend meals")
    print("6. Remove used food")
    print("7. View fridge summary")
    print("8. Save and exit")


def main():
    """
    Main function of the FridgeMate program.
    """
    food_items = load_food_items()

    while True:
        display_menu()

        choice = input("Choose an option from 1 to 8: ").strip()

        if choice == "1":
            add_food_item(food_items)

        elif choice == "2":
            view_all_food_items(food_items)

        elif choice == "3":
            check_expiring_soon(food_items)

        elif choice == "4":
            check_expired_food(food_items)

        elif choice == "5":
            recommend_meals(food_items)

        elif choice == "6":
            remove_food_item(food_items)

        elif choice == "7":
            view_fridge_summary(food_items)

        elif choice == "8":
            save_food_items(food_items)
            print("Your fridge data has been saved. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
