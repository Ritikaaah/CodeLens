import os
import subprocess

def calculate_total(price, quantity):
    unused_variable = 100

    total = price * quantity
    return total

password = "admin123"

def run_command(user_input):
    subprocess.call(user_input, shell=True)

print(calculate_total(100, 2))