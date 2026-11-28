"""Lesson 02 — Control flow: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-02-control-flow/examples.py
"""

from __future__ import annotations


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def loan_decision(credit_score: int, monthly_income: float) -> str:
    """Most specific condition first; only the first true branch runs."""
    if credit_score >= 700 and monthly_income >= 50_000:
        return "approve"
    elif credit_score >= 600:
        return "review"
    else:
        return "decline"


def decisions() -> None:
    section("1. if / elif / else")
    applicants = [(720, 80_000), (720, 20_000), (610, 90_000), (450, 10_000)]
    for score, income in applicants:
        print(f"score={score}, income={income:>6} -> {loan_decision(score, income)}")

    age = 17
    status = "adult" if age >= 18 else "minor"  # conditional expression
    print(f"age {age} -> {status}")


def truthiness() -> None:
    section("2. Truthiness")
    for value in [0, 0.0, "", "0", [], [0], None, "False", {}]:
        print(f"bool({value!r:>7}) = {bool(value)}")

    score = 0  # a valid score of zero!
    print("if score:            ->", "truthy" if score else "falsy (bug if 0 is valid)")
    print("if score is not None ->", "has a value" if score is not None else "missing")


def for_loops() -> None:
    section("3. for loops, range, enumerate, zip")
    print("range(10, 0, -3):", list(range(10, 0, -3)))
    cities = ["Accra", "Lagos", "Nairobi"]
    temps = [31, 29, 22]
    for index, (city, temp) in enumerate(zip(cities, temps, strict=True), start=1):
        print(f"{index}. {city:<8} {temp} °C")


def while_loops() -> None:
    section("4. while loop: savings growth")
    balance, months = 10_000.0, 0
    while balance < 20_000:
        balance *= 1.01
        months += 1
    print(f"Doubled after {months} months (balance {balance:,.2f})")


def break_continue_else() -> None:
    section("5. break, continue and loop else")
    for batch in ([120, -5, 300, 99_999, 40], [10, 20, -1, 30]):
        print(f"scanning {batch}")
        for amount in batch:
            if amount < 0:
                print(f"  skip invalid {amount}")
                continue
            if amount > 50_000:
                print(f"  suspicious: {amount}")
                break
        else:
            print("  no suspicious transactions")


def patterns() -> None:
    section("6. Loop patterns on model predictions")
    predictions = [1, 0, 1, 1, 0, 1]
    labels = [1, 0, 0, 1, 0, 0]

    correct = 0  # counter
    for pred, label in zip(predictions, labels, strict=True):
        if pred == label:
            correct += 1
    print(f"accuracy = {correct}/{len(labels)} = {correct / len(labels):.0%}")

    val_losses = [0.92, 0.71, 0.65, 0.66, 0.64, 0.69]
    best_loss, best_epoch = None, None  # min tracker
    for epoch, loss in enumerate(val_losses):
        if best_loss is None or loss < best_loss:
            best_loss, best_epoch = loss, epoch
    print(f"best validation loss {best_loss} at epoch {best_epoch}")


def gradient_descent_demo() -> None:
    section("7. Convergence loop: minimise f(x) = (x - 3)^2")
    x, learning_rate = 0.0, 0.1
    for step in range(1, 1000):
        gradient = 2 * (x - 3)  # derivative of (x - 3)^2
        new_x = x - learning_rate * gradient
        if abs(new_x - x) < 1e-6:
            print(f"converged after {step} steps: x = {new_x:.5f}")
            break
        x = new_x


def ussd(choice: str) -> str:
    match choice:
        case "1":
            return "Check balance"
        case "2":
            return "Send money"
        case "3" | "4":
            return "Buy airtime or bundles"
        case _:
            return "Invalid option"


def pattern_matching() -> None:
    section("8. match: a USSD menu")
    for choice in ["1", "2", "4", "7"]:
        print(f"*123# -> {choice} -> {ussd(choice)}")


def main() -> None:
    decisions()
    truthiness()
    for_loops()
    while_loops()
    break_continue_else()
    patterns()
    gradient_descent_demo()
    pattern_matching()


if __name__ == "__main__":
    main()
