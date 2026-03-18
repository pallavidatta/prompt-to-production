import argparse
import csv

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    desc = row.get("description", "").lower()
    
    category = "Other"
    priority = "Standard"
    flag = ""
    reason_words = []
    
    # Category Matching
    if "pothole" in desc:
        category = "Pothole"
        reason_words.append("pothole")
    elif "flood" in desc:
        if "drain block" in desc:
            category = "Other"
            flag = "NEEDS_REVIEW"
            reason_words.extend(["flooded", "drain blocked"])
        else:
            category = "Flooding"
            reason_words.append("flooded")
    elif "streetlight" in desc or "lights out" in desc:
        if "heritage" in desc:
            category = "Other"
            flag = "NEEDS_REVIEW"
            reason_words.extend(["heritage", "lights out"])
        else:
            category = "Streetlight"
            reason_words.append("streetlight")
    elif "garbage" in desc or "waste" in desc:
        category = "Waste"
        reason_words.append("waste")
    elif "music" in desc or "noise" in desc:
        category = "Noise"
        reason_words.append("music")
    elif "road surface" in desc or "footpath" in desc:
        category = "Road Damage"
        reason_words.append("road/footpath damage")
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"
        reason_words.append("ambiguous description")
        
    # Priority Matching
    severity_keywords = ["injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"]
    found_sev = [k for k in severity_keywords if k in desc]
    if found_sev:
        priority = "Urgent"
        reason_words.extend(found_sev)
        
    reason = f"Description explicitly states: {', '.join(reason_words)}."

    return {
        "complaint_id": row.get("complaint_id", ""),
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    }

def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    """
    try:
        with open(input_path, mode="r", encoding="utf-8") as infile:
            reader = csv.DictReader(infile)
            rows = list(reader)
    except Exception as e:
        print(f"Error reading {input_path}: {e}")
        return

    results = []
    for row in rows:
        try:
            res = classify_complaint(row)
            results.append(res)
        except Exception as e:
            print(f"Error classifying row {row.get('complaint_id', 'UNKNOWN')}: {e}")
            # Ensure it produces output even if failed
            results.append({
                "complaint_id": row.get("complaint_id", "UNKNOWN"),
                "category": "Other",
                "priority": "Low",
                "reason": f"Error: {str(e)}",
                "flag": "ERROR"
            })

    if not results:
        return

    fieldnames = ["complaint_id", "category", "priority", "reason", "flag"]
    try:
        with open(output_path, mode="w", newline="", encoding="utf-8") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
    except Exception as e:
        print(f"Error writing to {output_path}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
