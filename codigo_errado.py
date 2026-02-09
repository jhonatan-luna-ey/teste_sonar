import os
import sys
import subprocess

def add_numbers(a: float, b: float):
    # Input validation for numeric types
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError("Both arguments must be numbers")
    result = a + b
    print(result)

def show_vulnerability(name: str):
    # Sanitize name to prevent command injection
    sanitized_name = subprocess.list2cmdline([name])
    subprocess.run(['echo', 'Hello,', sanitized_name])

def main():
    if len(sys.argv) > 1:
        input_name = sys.argv[1]
        # Validate input_name to prevent unexpected behavior
        if not input_name.isprintable():
            raise ValueError("Input name contains non-printable characters")
    else:
        input_name = "World"
    show_vulnerability(input_name)
    
    # Replace magic values with named constants
    FIRST_NUMBER = 2
    SECOND_NUMBER = 2
    add_numbers(FIRST_NUMBER, SECOND_NUMBER)

main()