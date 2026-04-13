"""
Simple Apriori comparison using pure Python.

"""

import math
import os
import statistics
import sys
import time

from apyori import apriori


def load_arff_file(file_path):
    relation_name = ""
    attribute_names = []
    data_rows = []
    inside_data_section = False

    with open(file_path, "r", encoding="utf-8") as dataset_file:
        for raw_line in dataset_file:
            line = raw_line.strip()

            if not line:
                continue

            if line.startswith("%"):
                continue

            lower_line = line.lower()

            if lower_line.startswith("@relation"):
                relation_name = line.split(None, 1)[1].strip().strip("'").strip('"')
                continue

            if lower_line.startswith("@attribute"):
                if "'" in line:
                    attribute_name = line.split("'", 2)[1]
                elif '"' in line:
                    attribute_name = line.split('"', 2)[1]
                else:
                    parts = line.split()
                    attribute_name = parts[1]

                attribute_names.append(attribute_name)
                continue

            if lower_line.startswith("@data"):
                inside_data_section = True
                continue

            if inside_data_section:
                row_values = [value.strip() for value in line.split(",")]
                data_rows.append(row_values)

    return relation_name, attribute_names, data_rows


def build_transactions(attribute_names, data_rows):
    if attribute_names and attribute_names[-1].lower() == "total":
        item_names = attribute_names[:-1]
    else:
        item_names = attribute_names[:]

    transactions = []

    for row in data_rows:
        transaction = []

        for column_index, item_name in enumerate(item_names):
            cell_value = row[column_index].strip().lower()

            if cell_value in ("t", "true", "1", "yes", "y"):
                transaction.append(item_name)

        transactions.append(transaction)

    return transactions


def remove_small_transactions(transactions, min_items):
    filtered_transactions = []

    for transaction in transactions:
        if len(transaction) >= min_items:
            filtered_transactions.append(transaction)

    return filtered_transactions


def calculate_transaction_statistics(transactions):
    transaction_lengths = [len(transaction) for transaction in transactions]

    if len(transaction_lengths) == 1:
        q1 = transaction_lengths[0]
        q3 = transaction_lengths[0]
    else:
        quartiles = statistics.quantiles(transaction_lengths, n=4, method="inclusive")
        q1 = quartiles[0]
        q3 = quartiles[2]

    return {
        "count": len(transaction_lengths),
        "min": min(transaction_lengths),
        "max": max(transaction_lengths),
        "mean": statistics.mean(transaction_lengths),
        "median": statistics.median(transaction_lengths),
        "q1": q1,
        "q3": q3,
        "std_dev": statistics.pstdev(transaction_lengths),
    }


def choose_filter_threshold(transaction_stats, threshold_choice):
    if threshold_choice is None:
        threshold_choice = "median"

    text_choice = str(threshold_choice).strip().lower()

    if text_choice.isdigit():
        return int(text_choice), "manual number"

    if text_choice == "q1":
        return max(2, math.ceil(transaction_stats["q1"])), "lower quartile (Q1)"

    if text_choice == "median":
        return max(2, math.ceil(transaction_stats["median"])), "median"

    if text_choice == "mean":
        return max(2, math.ceil(transaction_stats["mean"])), "mean"

    raise ValueError(
        "Unknown threshold choice: "
        + str(threshold_choice)
        + "\nUse q1, median, mean, or a number such as 18."
    )


def run_apriori_and_count_rules(transactions, min_support, min_confidence, min_lift, max_length):
    start_time = time.time()

    apriori_result = apriori(
        transactions,
        min_support=min_support,
        min_confidence=min_confidence,
        min_lift=min_lift,
        max_length=max_length,
    )

    result_list = list(apriori_result)
    total_time = time.time() - start_time

    rule_count = 0

    for relation_record in result_list:
        for ordered_statistic in relation_record.ordered_statistics:
            if ordered_statistic.items_base and ordered_statistic.items_add:
                rule_count += 1

    return rule_count, total_time


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    dataset_path = argv[0] if len(argv) > 0 else "supermarket.arff"
    threshold_choice = argv[1] if len(argv) > 1 else "median"

    minimum_support = 0.02
    minimum_confidence = 0.30
    minimum_lift = 1.00
    maximum_rule_length = 3

    if not os.path.exists(dataset_path):
        raise FileNotFoundError(
            "Dataset not found: "
            + dataset_path
            + "\nPut supermarket.arff in this folder or pass the full path on the command line."
        )

    relation_name, attribute_names, data_rows = load_arff_file(dataset_path)
    transactions = build_transactions(attribute_names, data_rows)
    transaction_stats = calculate_transaction_statistics(transactions)
    min_items_to_keep, threshold_method = choose_filter_threshold(transaction_stats, threshold_choice)
    minimum_support_count = math.ceil(minimum_support * len(transactions))

    print("Dataset loaded:", dataset_path)
    print("Relation name:", relation_name)
    print("Number of raw rows:", len(data_rows))
    print("Number of raw columns:", len(attribute_names))
    print("Number of transactions:", len(transactions))
    print("Minimum items in one transaction:", transaction_stats["min"])
    print("Average items per transaction:", round(transaction_stats["mean"], 2))
    print("Median items per transaction:", transaction_stats["median"])
    print("Q1 (lower quartile):", transaction_stats["q1"])
    print("Q3 (upper quartile):", transaction_stats["q3"])
    print("Maximum items in one transaction:", transaction_stats["max"])
    print("Standard deviation:", round(transaction_stats["std_dev"], 2))
    print("Minimum support fraction for baseline:", minimum_support)
    print("Minimum support count used for both runs:", minimum_support_count)
    print("Threshold choice method:", threshold_method)
    print("Minimum items required to keep a transaction:", min_items_to_keep)
    print()

    baseline_rule_count, baseline_time = run_apriori_and_count_rules(
        transactions,
        minimum_support_count / len(transactions),
        minimum_confidence,
        minimum_lift,
        maximum_rule_length,
    )

    print("BASELINE APRIORI")
    print("Rules found:", baseline_rule_count)
    print("Execution time (seconds):", round(baseline_time, 4))
    print()

    filtered_transactions = remove_small_transactions(transactions, min_items_to_keep)

    if not filtered_transactions:
        raise ValueError(
            "Filtering removed every transaction. "
            "Use a smaller minimum-items threshold."
        )

    filtered_support = minimum_support_count / len(filtered_transactions)
    removed_transactions = len(transactions) - len(filtered_transactions)
    removed_percent = (removed_transactions / len(transactions)) * 100

    print("FILTER STEP")
    print("Threshold used:", min_items_to_keep)
    print("Rows before filtering:", len(transactions))
    print("Rows after filtering:", len(filtered_transactions))
    print("Rows removed:", removed_transactions)
    print("Percentage removed:", round(removed_percent, 2))
    print("Support fraction used after filtering:", round(filtered_support, 4))
    print()

    improved_rule_count, improved_time = run_apriori_and_count_rules(
        filtered_transactions,
        filtered_support,
        minimum_confidence,
        minimum_lift,
        maximum_rule_length,
    )

    print("IMPROVED APRIORI (WITH PRE-FILTERING)")
    print("Rules found:", improved_rule_count)
    print("Execution time (seconds):", round(improved_time, 4))
    print()

    print("COMPARISON")
    print("Original time (seconds):", round(baseline_time, 4))
    print("Improved time (seconds):", round(improved_time, 4))
    print("Time difference (original - improved):", round(baseline_time - improved_time, 4))
    print("Original rule count:", baseline_rule_count)
    print("Improved rule count:", improved_rule_count)


if __name__ == "__main__":
    main()
