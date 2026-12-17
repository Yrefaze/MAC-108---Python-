first_name = input("Enter your first name: ").strip()
current_age = int(input("Enter your current age: ").strip())
dream_salary = float(input("Enter your dream salary: ").strip())

college_input = input("Are you currently enrolled in college? (True/False): ").strip().lower()
if college_input in ("true", "t", "yes", "y", "1"):
    enrolled_in_college = True
elif college_input in ("false", "f", "no", "n", "0"):
    enrolled_in_college = False
else:
    enrolled_in_college = False

print(
    f"Hello {first_name}! You are {current_age} years old and hope to make "
    f"{dream_salary:.2f} dollars. Currently enrolled in college: {enrolled_in_college}."
)
