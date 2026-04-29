# Warehouse Storage Optimization Using Genetic Algorithm

## Overview
This project implements a Genetic Algorithm (GA) to solve a real-world warehouse storage optimization problem. The goal is to determine the optimal placement of 20 different products across 8 warehouse zones while adhering to strict operational and safety constraints. The algorithm minimizes penalty scores related to weight capacities, fragile item protection, hazardous material isolation, temperature control, and categorical compatibility.

## Features
* **Genetic Algorithm Implementation:** Features customizable population sizes, generations, and mutation rates.
* **Strict Constraint Checking:** Evaluates and penalizes fitness based on 9 distinct warehouse rules (e.g., keeping food and chemicals separated, respecting zone weight limits).
* **Automated Data Loading:** Dynamically reads product and zone characteristics from `products.csv` and `zones.csv`.
* **Bonus Task Included:** Automatically exports the optimized storage plan, product details, and GA summary to a beautifully formatted Excel workbook (`warehouse_storage_plan.xlsx`) using `openpyxl`.

## Files Included
* `i230508_D.py`: The main Python script containing the Genetic Algorithm. *(Note: You may need to rename this based on your instructor's submission guidelines).*
* `products.csv`: Dataset containing the 20 products and their specific characteristics (weight, category, fragility, etc.).
* `zones.csv`: Dataset containing the 8 warehouse zones and their weight capacities.
* `warehouse_storage_plan.xlsx`: The generated output file (Bonus Task) containing the final optimized storage plan.

## Requirements
* Python 3.x
* `openpyxl` library (required for the bonus Excel export task)

You can install the required library using pip:
```bash
pip install openpyxl
