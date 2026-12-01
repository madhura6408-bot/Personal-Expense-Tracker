
import csv
import os
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

filename = "expenses.csv"

if not os.path.exists(filename):
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Date", "Category", "Amount", "Description"])

while True:
    date = input("Enter date (DD-MM-YYYY): ").strip()
    try:
        datetime.strptime(date, "%d-%m-%Y")
        break
    except ValueError:
        print("Invalid format. Please use DD-MM-YYYY (e.g., 01-12-2026).")

category = input("Enter category: ").strip()
amount = float(input("Enter amount: "))
description = input("Enter description: ").strip()

with open(filename, "a", newline="") as file:
    writer = csv.writer(file)
    writer.writerow([date, category, amount, description])

print("Expense added successfully!")

data = pd.read_csv(filename)

print("\nAll Expenses:")
print(data)

total = data["Amount"].sum()
print("Total Expenses:", total)

# Monthly Expense Calculation
data["Month"] = pd.to_datetime(
    data["Date"].astype(str).str.strip(),
    format="mixed",
    dayfirst=True
).dt.strftime("%m-%Y")

month = input("Enter month (MM-YYYY): ").strip()
monthly_total = data[data["Month"] == month]["Amount"].sum()
print("Monthly Expenses:", monthly_total)

# Category Pie Chart
category_total = data.groupby("Category")["Amount"].sum()
category_total.plot(kind="pie", autopct="%1.1f%%")
plt.title("Expense Distribution")
plt.ylabel("")
plt.show()
# Bar Chart

import matplotlib.pyplot as plt

category_total = data.groupby("Category")["Amount"].sum()

category_total.plot(kind="bar")

plt.title("Expenses by Category")
plt.xlabel("Category")
plt.ylabel("Amount")

plt.show()
# Monthly Expense Chart

monthly_data = data.groupby("Month")["Amount"].sum()

monthly_data.plot(kind="bar")

plt.title("Monthly Expenses")
plt.xlabel("Month")
plt.ylabel("Amount")

plt.show()