# Campus Lost and Found Management System

A beginner-friendly Python command-line project for reporting and searching lost and found belongings on a university campus.

## Features
- Report lost items
- Report found items
- View all records
- Search by keyword
- Compare lost and found reports using a rule-based matching score
- Record claims and mark items as returned
- Store records persistently in a CSV file

## Requirements
- Python 3.8 or later
- No third-party libraries required

## Run the project
1. Download or clone this repository.
2. Open a terminal in this folder.
3. Run:

   ```bash
   python3 main.py
   ```

4. The program creates `lost_found.csv` automatically the first time it runs.

## Matching logic
The program compares an open lost report with open found reports:
- Same category: 30 points
- Exact item name: 30 points (shared word: 15 points)
- Same campus location: 25 points
- Report dates within 7 days: 15 points

The maximum score is 100. A match score is only a suggestion; the item must be verified by an authorized person before it is returned.

## Data and privacy
The CSV file stores the name entered by the person reporting an item. For demonstrations, use fictional names and sample records. Do not put private phone numbers, student IDs, passwords, or other sensitive information in a public repository.

## Current limitations
- This is a local command-line prototype, not a live university service.
- It does not verify a claimant's identity.
- The matching rules are simple and may produce false matches.
- Anyone with access to the local CSV file can view or edit its contents.

## Acknowledgements
Add the resources, documentation, and learning tools actually used by your team in the final submission.
