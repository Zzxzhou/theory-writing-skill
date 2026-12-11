"""Find support gaps and conflicting outcomes in a finite assignment table."""
import argparse
import csv
from fractions import Fraction


def inspect_design(rows, exposures):
    seen = set()
    mass = {}
    totals = {}
    first = {}
    witnesses = {}
    for line, row in enumerate(rows, 2):
        if None in row or not all(row.get(key) for key in ("assignment", "probability", "exposure")):
            raise ValueError(f"Check CSV columns on line {line}")
        assignment = row["assignment"].strip()
        exposure = row["exposure"].strip()
        probability = Fraction(row["probability"])
        if not assignment or assignment in seen or not exposure:
            raise ValueError("Supply unique assignments and nonempty exposures")
        seen.add(assignment)
        if probability < 0:
            raise ValueError("Negative probability for " + assignment)
        if probability == 0:
            continue
        if not row.get("outcome"):
            raise ValueError("Missing potential outcome for " + assignment)
        outcome = Fraction(row["outcome"])
        mass[exposure] = mass.get(exposure, 0) + probability
        totals[exposure] = totals.get(exposure, 0) + probability * outcome
        label, value = first.setdefault(exposure, (assignment, outcome))
        if outcome != value:
            witnesses.setdefault(exposure, (label, value, assignment, outcome))
    if sum(mass.values()) != 1:
        raise ValueError("Assignment probabilities must sum to one. Use exact fractions.")

    lines = []
    means = []
    for exposure in exposures:
        if exposure not in mass:
            lines.append(f"{exposure}: zero support")
            continue
        mean = totals[exposure] / mass[exposure]
        means.append(mean)
        lines.append(f"{exposure}: probability {mass[exposure]}, conditional mean {mean}")
        if exposure in witnesses:
            left, y_left, right, y_right = witnesses[exposure]
            lines.append(f"  Same exposure, different outcomes: {left} -> {y_left}, {right} -> {y_right}")
    if len(means) == 2:
        lines.append(f"Conditional contrast: {means[0] - means[1]}")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=argparse.FileType("r"), help="CSV path, or - for stdin")
    parser.add_argument("exposures", nargs=2, help="First exposure minus second exposure")
    args = parser.parse_args()
    try:
        with args.table as table:
            for line in inspect_design(csv.DictReader(table), args.exposures):
                print(line)
    except (ValueError, ZeroDivisionError, csv.Error) as exc:
        parser.error(f"Invalid finite design: {exc}")


if __name__ == "__main__":
    main()
