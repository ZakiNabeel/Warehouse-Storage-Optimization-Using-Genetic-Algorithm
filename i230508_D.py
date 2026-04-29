import csv
import random
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side


##Loading Data from csvs
def load_products(filepath):
    products = []
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            products.append({
                "id":         row["id"],
                "name":       row["name"],
                "weight":     int(row["weight"]),
                "category":   row["category"],
                "fragile":    row["fragile"] == "True",
                "hazardous":  row["hazardous"] == "True",
                "temp_ctrl":  row["temp_ctrl"] == "True",
                "demand":     row["demand"]      # "High" / "Medium" / "Low"
            })
    return products

def load_zones(filepath):
    zones = []
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            zones.append({
                "id":          row["id"],
                "description": row["description"],
                "capacity":    int(row["capacity"])
            })
    return zones

#########################

products = load_products("products.csv")
zones    = load_zones("zones.csv")

# Quick access helpers you'll need in the fitness function
zone_capacity = [z["capacity"] for z in zones]   # index 0 = Z1


# --- Chromosome ---
def random_chromosome():
    return [random.randint(0, 7) for _ in range(20)]

##Fitness Function

##Fragile item placed outside Z3
def penalty_fragile(chrom):
    penalty = 0
    for i, product in enumerate(products):
        if product["fragile"] and chrom[i] != 2:  # Z3 = index 2
            penalty += 8
    return penalty

##Hazardous item placed outside Z5
def penalty_hazardous(chrom):
    penalty = 0
    for i, product in enumerate(products):
        if product["hazardous"] and chrom[i] != 4:  # Z5 = index 4
            penalty += 10
    return penalty

##Temperature-sensitive item placed outside Z4 or Z8
def penalty_temp_ctrl(chrom):
    penalty = 0
    for i, product in enumerate(products):
        if product["temp_ctrl"] and chrom[i] not in [3, 7]:  # Z4 or Z8
            penalty += 9
    return penalty

##High-demand item not placed in Z6
def penalty_high_demand(chrom):
    penalty = 0
    for i, product in enumerate(products):
        if product["demand"] == "High" and chrom[i] != 5:  # Z6 = index 5
            penalty += 5
    return penalty

##Heavy item (>40 kg) not placed in Z1
def penalty_heavy(chrom):
    penalty = 0
    for i, product in enumerate(products):
        if product["weight"] > 40 and chrom[i] != 0:  # Z1 = index 0
            penalty += 4
    return penalty

##Zone weight capacity exceeded
def penalty_weight_capacity(chrom):
    zone_weights = [0] * 8
    for i, zone_idx in enumerate(chrom):
        zone_weights[zone_idx] += products[i]["weight"]
    
    penalty = 0
    for z in range(8):
        excess = zone_weights[z] - zone_capacity[z]
        if excess > 0:
            penalty += excess * 2
    return penalty

##Food and Chemical items sharing a zone
def penalty_food_chemical(chrom):
    penalty = 0
    food_indices     = [i for i, p in enumerate(products) if p["category"] == "Food"]
    chemical_indices = [i for i, p in enumerate(products) if p["category"] == "Chemical"]
    
    for f in food_indices:
        for c in chemical_indices:
            if chrom[f] == chrom[c]:
                penalty += 15
    return penalty

##Compatible items stored in different zones
def penalty_compatibility(chrom):
    penalty = 0
    for i in range(len(products)):
        for j in range(i + 1, len(products)):
            if products[i]["category"] == products[j]["category"]:
                if chrom[i] != chrom[j]:
                    penalty += 3
    return penalty


##Non-eligible product placed in Z8
def penalty_loading_dock(chrom):
    # Eligible = temp_ctrl AND high_demand 
    eligible = {i for i, p in enumerate(products) 
                if p["temp_ctrl"] and p["demand"] == "High"}
    penalty = 0
    for i, zone_idx in enumerate(chrom):
        if zone_idx == 7 and i not in eligible:
            penalty += 12
    return penalty    

def fitness(chrom):
    penalty = 0
    penalty += penalty_weight_capacity(chrom)
    penalty += penalty_fragile(chrom)
    penalty += penalty_hazardous(chrom)
    penalty += penalty_temp_ctrl(chrom)
    penalty += penalty_high_demand(chrom)
    penalty += penalty_heavy(chrom)
    penalty += penalty_compatibility(chrom)
    penalty += penalty_food_chemical(chrom)
    penalty += penalty_loading_dock(chrom)
    return penalty

test_chrom = random_chromosome()
print("Fitness of test chromosome:", fitness(test_chrom))




# ---- GA Parameters ----
POP_SIZE   = 100
GENERATIONS = 5000
MUTATION_RATE = 0.05
NUM_PRODUCTS = len(products)   # 20
NUM_ZONES    = len(zones)      # 8


def select(pop, arena_size=5):
    # Tournament Selection: randomly pick arena_size individuals, return the fittest
    contestants = random.sample(pop, arena_size)
    winner = contestants[0]
    for individual in contestants[1:]:
        if fitness(individual) < fitness(winner):
            winner = individual
    return winner

def crossover(parent1, parent2):
    # Two-point crossover: taking middle segment from parent2, rest from parent1
    point1 = random.randint(1, NUM_PRODUCTS - 2)
    point2 = random.randint(point1 + 1, NUM_PRODUCTS - 1)
    child = parent1[:point1] + parent2[point1:point2] + parent1[point2:]
    return child

def mutate(individual, mutate_prob):
    # Randomly reassigning some genes to maintain population diversity
    result = individual[:]
    for idx in range(NUM_PRODUCTS):
        if random.random() < mutate_prob:
            result[idx] = random.randint(0, NUM_ZONES - 1)
    return result

def run_ga(num_individuals, max_generations, mutate_prob):
    pop              = [random_chromosome() for _ in range(num_individuals)]
    best_solution    = None
    best_score       = float('inf')
    no_improve_count = 0
    NO_IMPROVE_LIMIT = 300
    generations_run  = 0          # track this

    for gen in range(1, max_generations + 1):
        generations_run = gen     # update every loop

        pop.sort(key=fitness)
        gen_score = fitness(pop[0])

        if gen_score < best_score:
            best_score       = gen_score
            best_solution    = pop[0][:]
            no_improve_count = 0
        else:
            no_improve_count += 1

        if gen % 10 == 0:
            print(f"Generation {gen}/{max_generations}  →  Best Score: {best_score}")

        if no_improve_count >= NO_IMPROVE_LIMIT:
            print(f"\nNo improvement for {NO_IMPROVE_LIMIT} generations. Stopping early.")
            break

        if gen == max_generations:
            print(f"\nMax generations reached.")
            break

        next_gen = pop[:10]
        while len(next_gen) < num_individuals:
            parent1 = select(pop)
            parent2 = select(pop)
            child   = crossover(parent1, parent2)
            child   = mutate(child, mutate_prob)
            next_gen.append(child)

        pop = next_gen

    return best_solution, generations_run   # return both

def print_results(chrom, generations_run):
    print("\n========== Optimal Storage Plan ==========")
    for z in range(NUM_ZONES):
        assigned = [products[i]["name"] for i in range(NUM_PRODUCTS) if chrom[i] == z]
        label    = zones[z]["id"]
        content  = ", ".join(assigned) if assigned else "(empty)"
        print(f"  {label}: {content}")

    print(f"\n  Best Fitness Score : {fitness(chrom)}")
    print(f"  Generations Run    : {generations_run}")

    print("\n========== Remaining Violations ==========")
    violations_found = False

    for i, product in enumerate(products):
        zone_idx = chrom[i]
        name     = product["name"]

        if product["fragile"] and zone_idx != 2:
            print(f"  ! {name} is fragile but placed in Z{zone_idx+1} (should be Z3)")
            violations_found = True
        if product["hazardous"] and zone_idx != 4:
            print(f"  ! {name} is hazardous but placed in Z{zone_idx+1} (should be Z5)")
            violations_found = True
        if product["temp_ctrl"] and zone_idx not in [3, 7]:
            print(f"  ! {name} needs temp control but placed in Z{zone_idx+1} (should be Z4/Z8)")
            violations_found = True
        if product["demand"] == "High" and zone_idx != 5:
            print(f"  ! {name} is high demand but not in Z6")
            violations_found = True
        if product["weight"] > 40 and zone_idx != 0:
            print(f"  ! {name} is over 40kg but not in Z1")
            violations_found = True
        if zone_idx == 7:
            eligible = product["temp_ctrl"] and product["demand"] == "High"
            if not eligible:
                print(f"  ! {name} is not eligible for Z8")
                violations_found = True

    if not violations_found:
        print("  None — all constraints satisfied!")


##########bonus
def export_to_excel(chrom, generations_run, filename="warehouse_storage_plan.xlsx"):

    wb = openpyxl.Workbook()

    # ── Sheet 1: Storage Plan ──────────────────────────────
    ws1 = wb.active
    ws1.title = "Storage Plan"

    # Header row styling
    header_fill = PatternFill(fill_type="solid", fgColor="2F75B6")
    header_font = Font(bold=True, color="FFFFFF")
    center      = Alignment(horizontal="center")
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    )

    headers = ["Zone", "Description", "Capacity (kg)", "Products Assigned", "Total Weight (kg)", "Space Used (%)"]
    for col, h in enumerate(headers, 1):
        cell            = ws1.cell(row=1, column=col, value=h)
        cell.fill       = header_fill
        cell.font       = header_font
        cell.alignment  = center
        cell.border     = thin_border

    # Zone rows
    zone_fills = {
        "Z1": "FCE4D6", "Z2": "EDEDED", "Z3": "E2EFDA",
        "Z4": "DDEBF7", "Z5": "FFE699", "Z6": "F4B942",
        "Z7": "D9D9D9", "Z8": "BDD7EE"
    }

    for z in range(NUM_ZONES):
        assigned_names  = [products[i]["name"] for i in range(NUM_PRODUCTS) if chrom[i] == z]
        total_weight    = sum(products[i]["weight"] for i in range(NUM_PRODUCTS) if chrom[i] == z)
        capacity        = zone_capacity[z]
        space_used      = round((total_weight / capacity) * 100, 1)
        zone_id         = zones[z]["id"]
        row_fill        = PatternFill(fill_type="solid", fgColor=zone_fills[zone_id])

        row_data = [
            zone_id,
            zones[z]["description"],
            capacity,
            ", ".join(assigned_names) if assigned_names else "(empty)",
            total_weight,
            f"{space_used}%"
        ]

        for col, val in enumerate(row_data, 1):
            cell            = ws1.cell(row=z + 2, column=col, value=val)
            cell.fill       = row_fill
            cell.alignment  = Alignment(horizontal="center", wrap_text=True)
            cell.border     = thin_border

    # Column widths
    ws1.column_dimensions["A"].width = 8
    ws1.column_dimensions["B"].width = 30
    ws1.column_dimensions["C"].width = 15
    ws1.column_dimensions["D"].width = 55
    ws1.column_dimensions["E"].width = 18
    ws1.column_dimensions["F"].width = 15

    # ── Sheet 2: Product Details ───────────────────────────
    ws2 = wb.create_sheet("Product Details")

    headers2 = ["Product ID", "Name", "Weight (kg)", "Category", "Fragile",
                "Hazardous", "Temp Ctrl", "Demand", "Assigned Zone"]
    for col, h in enumerate(headers2, 1):
        cell            = ws2.cell(row=1, column=col, value=h)
        cell.fill       = header_fill
        cell.font       = header_font
        cell.alignment  = center
        cell.border     = thin_border

    for i, product in enumerate(products):
        zone_label  = zones[chrom[i]]["id"]
        row_data2   = [
            product["id"],
            product["name"],
            product["weight"],
            product["category"],
            "Yes" if product["fragile"]   else "No",
            "Yes" if product["hazardous"] else "No",
            "Yes" if product["temp_ctrl"] else "No",
            product["demand"],
            zone_label
        ]
        for col, val in enumerate(row_data2, 1):
            cell            = ws2.cell(row=i + 2, column=col, value=val)
            cell.alignment  = Alignment(horizontal="center")
            cell.border     = thin_border

    for col_letter, width in zip("ABCDEFGHI", [10, 22, 12, 14, 8, 10, 10, 10, 14]):
        ws2.column_dimensions[col_letter].width = width

    # ── Sheet 3: Summary ──────────────────────────────────
    ws3 = wb.create_sheet("Summary")

    summary_data = [
        ["Metric", "Value"],
        ["Best Fitness Score", fitness(chrom)],
        ["Generations Run", generations_run],
        ["Total Products", NUM_PRODUCTS],
        ["Total Zones", NUM_ZONES],
        ["Population Size", 200],
        ["Mutation Rate", "15%"],
    ]

    for r, (label, value) in enumerate(summary_data, 1):
        for c, val in enumerate([label, value], 1):
            cell            = ws3.cell(row=r, column=c, value=val)
            cell.border     = thin_border
            cell.alignment  = Alignment(horizontal="center")
            if r == 1:
                cell.fill   = header_fill
                cell.font   = header_font

    ws3.column_dimensions["A"].width = 25
    ws3.column_dimensions["B"].width = 20

    wb.save(filename)
    print(f"\nExcel file saved: {filename}")


# ── Run ──
best, gens = run_ga(num_individuals=200, max_generations=50000, mutate_prob=0.15)
print_results(best, gens)    # now shows actual generations
export_to_excel(best, gens)
