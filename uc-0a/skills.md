# skills.md — UC-0A Complaint Classifier

skills:
  - name: classify_complaint
    description: Classifies a single citizen complaint description into a specific category, priority, reason, and flag.
    input: String (a single text description of a civic complaint).
    output: JSON object containing `category` (string), `priority` (string), `reason` (string), and `flag` (string).
    error_handling: If the input is fundamentally invalid or unparseable, return category as "Other", priority as "Low", a generic fallback reason, and flag as "ERROR". If ambiguous, set flag to "NEEDS_REVIEW".

  - name: batch_classify
    description: Reads an input CSV file of complaints, applies `classify_complaint` to every row, and writes the results to an output CSV.
    input: File path (string) to the input CSV containing complaints.
    output: File path (string) to the newly created output CSV with classifications.
    error_handling: If the input CSV is missing or malformed, raise a clear FileNotFoundError or ValueError. If an individual row fails, skip or log the error and continue processing the rest of the batch.
