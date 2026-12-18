import json
from math import ceil


def parse_line(line):
  cleaned = line.rstrip("\r\n")
  parts = cleaned.split(",")
  if len(parts) != 2:
    raise ValueError("expected 2 values")

  bread = parts[0].strip().lower()
  loaves_str = parts[1].strip()

  if not loaves_str.isdigit():
    raise ValueError("loaves must be a whole number")

  loaves = int(loaves_str)
  if loaves < 1 or loaves > 200:
    raise ValueError("loaves must be from 1 to 200")

  return (bread, loaves)


def trays_needed(loaves):
  return ceil(loaves / 12)


def load_totals(filename):
  try:
    with open(filename, "r", encoding="utf-8") as file:
      return json.load(file)
  except FileNotFoundError:
    return {}


def main():
  totals = load_totals("totals.json")

  lines = []
  found = True
  try:
    with open("today.csv", "r", encoding="utf-8") as file:
      file.readline()  # Skip header (line 1)
      for line in file:
        lines.append(line)
  except FileNotFoundError:
    print("File today.csv not found")
    found = False

  if found:
    accepted = 0
    rejected = 0
    today_loaves = 0
    errors = []

    # Header is line 1, so the first line after header starts at line 2
    for line_number, line in enumerate(lines, start=2):
      if line.strip() == "":
        continue

      try:
        bread, loaves = parse_line(line)
      except ValueError as error:
        rejected += 1
        errors.append(f"line {line_number}: {error}")
      else:
        totals[bread] = totals.get(bread, 0) + loaves
        today_loaves += loaves
        accepted += 1

    with open("errors.txt", "w", encoding="utf-8") as error_file:
      for err in errors:
        error_file.write(f"{err}\n")

    with open("totals.json", "w", encoding="utf-8") as totals_file:
      json.dump(totals, totals_file, indent=2)

    with open("history.txt", "a", encoding="utf-8") as history_file:
      history_file.write(
          f"{accepted} accepted, {rejected} rejected, {today_loaves} loaves\n"
      )

    print(f"Accepted orders: {accepted}")
    print(f"Rejected orders: {rejected}")
    print(f"Loaves today: {today_loaves}")
    print(f"Trays needed: {trays_needed(today_loaves)}")

    if not totals:
      print("Totals: none")
    else:
      print("Totals:")
      top_bread = None
      top_loaves = -1
      for bread, count in totals.items():
        print(f"  {bread}: {count}")
        if count > top_loaves:
          top_loaves = count
          top_bread = bread
      print(f"Top bread: {top_bread} ({top_loaves} loaves)")


if __name__ == "__main__":
  main()