import os
import pyodbc
import pandas as pd
import argparse



# # --------------------------------------------------
# # 1️⃣ Credentials & Query Runner (fallback only)
# # --------------------------------------------------
os.environ['NO_PROXY'] = 'localhost,127.0.0.1,.vip.ebay.com,.stratus.ebay.com'
os.environ['no_proxy'] = 'localhost,127.0.0.1,.vip.ebay.com,.stratus.ebay.com'


## read credentials
def read_credentials(filepath='secrets.txt'):
    creds = {}
    with open(filepath, 'r') as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                creds[k] = v
    return creds["UID"], creds["PWD"]



# # --------------------------------------------------
# # 2️⃣ Data Retriever
# # --------------------------------------------------
def run_query(sql: str):
    uid, pwd = read_credentials()
    conn = pyodbc.connect(f"DSN=CarmelODBCDSII;UID={uid};PWD={pwd}", autocommit=True)
    return pd.read_sql(sql, conn)


def main():
    parser = argparse.ArgumentParser(description='Execute SQL query and save results to CSV')
    parser.add_argument('query', help='SQL query to execute')
    parser.add_argument('-o', '--output', default='query_results.csv', 
                       help='Output CSV filename (default: query_results.csv)')
    parser.add_argument('-f', '--file', help='Read SQL query from file instead of command line')
    
    args = parser.parse_args()
    
    # Get the SQL query either from command line argument or from file
    if args.file:
        try:
            with open(args.file, 'r') as f:
                query = f.read().strip()
            print(f"Reading query from file: {args.file}")
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found.")
            return
        except Exception as e:
            print(f"Error reading file: {e}")
            return
    else:
        query = args.query
    
    if not query or query.strip() == "":
        print("Error: Empty query provided.")
        return
    
    print(f"Executing query: {query[:100]}{'...' if len(query) > 100 else ''}")
    
    try:
        df = run_query(query)
        df.to_csv(args.output, index=False)
        print(f"Query executed successfully. Results saved to '{args.output}'")
        print(f"Number of rows returned: {len(df)}")
        if len(df) > 0:
            print(f"Columns: {', '.join(df.columns.tolist())}")
    except Exception as e:
        print(f"Error executing query: {e}")


if __name__ == "__main__":
    main()
