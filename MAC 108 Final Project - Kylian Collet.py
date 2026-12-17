from datetime import date, datetime
from typing import Any

import requests

CATEGORIES: tuple[str, ...] = (
    "Food",
    "Rent",
    "Freelance",
    "Utilities",
    "Entertainment",
)

API_URL: str = "https://open.er-api.com/v6/latest/USD"


class Transaction:
    """Represents a single income or expense record."""

    def __init__(
        self,
        amount: float,
        category: str,
        tx_type: str,
        tx_date: str | None = None,
    ) -> None:
        normalized_type = tx_type.strip().lower()
        if normalized_type not in ("income", "expense"):
            raise ValueError("Type must be 'income' or 'expense'.")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if category not in CATEGORIES:
            raise ValueError(f"Invalid category: {category}")

        # No date entered => default to today's ISO date 
        resolved_date = tx_date.strip() if tx_date else date.today().isoformat()
        datetime.strptime(resolved_date, "%Y-%m-%d")

        self.amount = round(float(amount), 2)
        self.category = category
        self.tx_type = normalized_type
        self.date = resolved_date

    def to_dict(self) -> dict[str, Any]:
        """Converts the transaction into a dictionary record."""
        return {
            "date": self.date,
            "type": self.tx_type,
            "category": self.category,
            "amount": self.amount,
        }

    def __str__(self) -> str:
        sign = "+" if self.tx_type == "income" else "-"
        return f"{self.date} | {self.tx_type.upper():<7} | {self.category:<13} | {sign}${self.amount:,.2f}"


class BudgetManager:
    """Stores transactions and calculates totals and unique activity sets."""

    def __init__(self) -> None:
        self.transactions: list[Transaction] = []

    def add_transaction(self, transaction: Transaction) -> None:
        self.transactions.append(transaction)

    def to_dict_list(self) -> list[dict[str, Any]]:
        return [tx.to_dict() for tx in self.transactions]

    def total_income(self) -> float:
        return round(sum(tx.amount for tx in self.transactions if tx.tx_type == "income"), 2)

    def total_expenses(self) -> float:
        return round(sum(tx.amount for tx in self.transactions if tx.tx_type == "expense"), 2)

    def net_balance(self) -> float:
        return round(self.total_income() - self.total_expenses(), 2)

    def unique_categories(self) -> set[str]:
        """Returns a set of distinct categories present in recorded transactions."""
        return {tx.category for tx in self.transactions}

    def unique_dates(self) -> set[str]:
        """Returns a set of distinct dates that have recorded activity."""
        return {tx.date for tx in self.transactions}

    


def fetch_usd_rates(url: str = API_URL) -> dict[str, float] | None:
    """Fetches live exchange rates from the public API and returns a rates dictionary."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data: dict[str, Any] = response.json()
    except requests.RequestException as exc:
        print(f"Connection error while calling API: {exc}")
        return None
    except ValueError:
        print("Invalid JSON received from API.")
        return None

    
    raw_rates = data.get("rates")
    if not isinstance(raw_rates, dict):
        print("Exchange rate dictionary missing in API response.")
        return None

    return {str(k).upper(): float(v) for k, v in raw_rates.items() if isinstance(v, (int, float))}


def log_transaction_flow(manager: BudgetManager) -> None:
    tx_type = input("Type ('income' or 'expense'): ").strip().lower()
    if tx_type not in ("income", "expense"):
        print("Invalid type. Please enter 'income' or 'expense'.")
        return

    print("Categories:", ", ".join(CATEGORIES))
    category = input("Category: ").strip()
    if category not in CATEGORIES:
        print("Category must match one of the tuple options.")
        return

    raw_amount = input("Amount: ").strip()
    try:
        amount = float(raw_amount)
    except ValueError:
        print("Please enter a valid numeric amount.")
        return

    
    raw_date = input("Date (YYYY-MM-DD, blank for today): ").strip()
    tx_date = raw_date if raw_date else None

    try:
        tx = Transaction(amount=amount, category=category, tx_type=tx_type, tx_date=tx_date)
        manager.add_transaction(tx)
        print("Transaction saved:", tx)
    except ValueError as exc:
        print(f"Validation error: {exc}")


def view_transactions_flow(manager: BudgetManager) -> None:
    if not manager.transactions:
        print("No transactions recorded yet.")
        return

    filter_type = input("Filter by 'all', 'income', or 'expense' [all]: ").strip().lower() or "all"
    if filter_type == "all":
        items = manager.transactions
    elif filter_type in ("income", "expense"):
       
        items = [tx for tx in manager.transactions if tx.tx_type == filter_type]
    else:
        print("Unknown filter option.")
        return

    print("\n--- Recorded Transactions ---")
    for index, tx in enumerate(items, start=1):
        print(f"{index}. {tx}")


def show_summary_flow(manager: BudgetManager) -> None:
    print("\n--- Summary ---")
    print(f"Total Income:   ${manager.total_income():,.2f}")
    print(f"Total Expenses: ${manager.total_expenses():,.2f}")
    print(f"Net Balance:    ${manager.net_balance():,.2f}")
    print("Unique Categories:", ", ".join(sorted(manager.unique_categories())) or "None")
    print("Unique Dates:     ", ", ".join(sorted(manager.unique_dates())) or "None")


def convert_balance_flow(manager: BudgetManager) -> None:
    target = input("Target currency code (e.g., EUR, CAD, GBP): ").strip().upper()
    if len(target) != 3 or not target.isalpha():
        print("Enter a 3-letter currency code.")
        return

    rates = fetch_usd_rates()
    if rates is None:
        return

    if target not in rates:
        print(f"Currency '{target}' not found.")
        return

    balance = manager.net_balance()
    converted = balance * rates[target]
    print(f"Net Balance (${balance:,.2f} USD) -> {converted:,.2f} {target} (rate: {rates[target]:.4f})")


def main() -> None:
    manager = BudgetManager()

    while True:
        print("\n1. Log Transaction")
        print("2. View Transactions")
        print("3. Net Balance & Unique Summary")
        print("4. Convert Balance via API")
        print("5. Exit")

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            log_transaction_flow(manager)
        elif choice == "2":
            view_transactions_flow(manager)
        elif choice == "3":
            show_summary_flow(manager)
        elif choice == "4":
            convert_balance_flow(manager)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Pick 1 through 5.")


if __name__ == "__main__":
    main()
