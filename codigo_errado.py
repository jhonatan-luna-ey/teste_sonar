import os
import sys
import subprocess

def add_numbers(a, b):
    result = a + b
    print(result)

def show_vulnerability(name):
    subprocess.run(['echo', 'Hello,', name])

def main():
    if len(sys.argv) > 1:
        name = sys.argv[1]
    else:
        name = "World"
    show_vulnerability(name)
    add_numbers(2, 2)

main()