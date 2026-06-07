# Largest Banks ETL Pipeline

## Project Description
This project implements an automated Extract, Transform, Load (ETL) pipeline to process global bank market capitalization data. 

- **Extract**: Scrapes the top 10 largest banks from an archived Wikipedia page into a pandas DataFrame.
- **Transform**: Converts market cap values from USD into GBP, EUR, and INR based on rates provided in `exchange_rate.csv`.
- **Load**: Exports the refined dataset to `Largest_banks_data.csv` and stores it in an SQLite database (`Banks.db`).
- **Analyze**: Executes sample SQL queries on the database to verify the data.

Execution milestones are logged with timestamps in `code_log.txt`.

## Prerequisites
Ensure Python is installed on your system. You will need the following libraries:
- `pandas`
- `numpy`
- `requests`
- `beautifulsoup4`
- `lxml`

To install the required dependencies, run:
```bash
pip install pandas numpy requests beautifulsoup4 lxml
```

## Execution
Run the main script from your terminal:
```bash
python banks_project.py
```
