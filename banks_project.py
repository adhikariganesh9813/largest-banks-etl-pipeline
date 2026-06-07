# Code for ETL operations on Country-GDP data

# Importing the required libraries
from datetime import datetime
import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup
import sqlite3


def log_progress(message):
    ''' This function logs the mentioned message of a given stage of the
    code execution to a log file. Function returns nothing'''
    timestamp_format = '%Y-%h-%d-%H:%M:%S'
    now = datetime.now()
    timestamp = now.strftime(timestamp_format)
    with open('code_log.txt', 'a') as f:
        f.write(timestamp + ' : ' + message + '\n')


def extract(url, table_attribs):
    ''' This function aims to extract the required
    information from the website and save it to a data frame. The
    function returns the data frame for further processing. '''
    page = requests.get(url).text
    soup = BeautifulSoup(page, 'lxml')

    heading = soup.find('span', {'id': 'By_market_capitalization'})
    table = heading.find_next('table')
    rows = table.find('tbody').find_all('tr')

    bank_names = []
    market_caps = []

    for row in rows:
        cols = row.find_all('td')
        if len(cols) >= 3:
            name = cols[1].get_text(strip=True)
            market_cap = float(cols[2].text.strip().replace('$','').replace(',',''))
            bank_names.append(name)
            market_caps.append(float(market_cap))

    df = pd.DataFrame({
        table_attribs[0]: bank_names,
        table_attribs[1]: market_caps
    })
    df = df.head(10)
    return df

def transform(df, csv_path):
    ''' This function accesses the CSV file for exchange rate
    information, and adds three columns to the data frame, each
    containing the transformed version of Market Cap column to
    respective currencies'''
    exchange_rate = pd.read_csv(csv_path).set_index('Currency').to_dict()['Rate']

    gbp_rate = float(exchange_rate['GBP'])
    eur_rate = float(exchange_rate['EUR'])
    inr_rate = float(exchange_rate['INR'])

    df['MC_GBP_Billion'] = [np.round(x * gbp_rate, 2) for x in df['MC_USD_Billion']]
    df['MC_EUR_Billion'] = [np.round(x * eur_rate, 2) for x in df['MC_USD_Billion']]
    df['MC_INR_Billion'] = [np.round(x * inr_rate, 2) for x in df['MC_USD_Billion']]

    return df


url = 'https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks'
table_attribs = ['Name', 'MC_USD_Billion']
csv_path = 'exchange_rate.csv'

log_progress("Preliminaries complete. Initiating ETL process")

df = extract(url, table_attribs)
# print(df)

log_progress("Data extraction complete. Initiating Transformation process")

df = transform(df, csv_path)
print(df)
print(df['MC_EUR_Billion'][4])

log_progress("Data transformation complete. Initiating Loading process")

# Load to CSV

def load_to_csv(df, output_path):
    df.to_csv(output_path, index=False)

output_path = './Largest_banks_data.csv'

load_to_csv(df, output_path)
log_progress("Data saved to CSV file")


# Load to database

def load_to_db(df, db_name, table_name):
    conn = sqlite3.connect(db_name)
    df.to_sql(table_name, conn, if_exists='replace', index=False)
    log_progress('SQL Connection initiated')
    conn.close()
    log_progress('Server Connection closed')

db_name = 'Banks.db'
table_name = 'Largest_banks'

load_to_db(df, db_name, table_name)
log_progress("Data loaded to Database as a table, Executing queries")


# Queries

def run_queries(query_statement, sql_connection):
    '''This function runs the stated query on the database, 
    prints the query statement, and prints the output.'''
    print(f"Query statement: \n{query_statement}")
    query_output = pd.read_sql(query_statement, sql_connection)
    print(query_output)
    print("\n" + "="*40 + "\n")

conn = sqlite3.connect('Banks.db')

query_1 = "SELECT * FROM Largest_banks"
run_queries(query_1, conn)

query_2 = "SELECT AVG(MC_GBP_Billion) FROM Largest_banks"
run_queries(query_2, conn)

query_3 = "SELECT Name from Largest_banks LIMIT 5"
run_queries(query_3, conn)

log_progress("Process Complete.")

conn.close()
log_progress("Server Connection closed")