import pandas as pd
import os

def process_data(input_file='data/raw.csv'):
    print("="*50)
    print("        ETL: Processing E-Commerce Data")
    print("="*50)

    # Load CSV file
    print(f"\nLoading file: {input_file}")
    df = pd.read_csv(input_file, encoding='latin1', on_bad_lines='skip')
    print(f"Loaded {df.shape[0]} rows and {df.shape[1]} columns")

    # Step 1: Removing duplicates row
    print("\n-- Removing duplicates --")
    before_rows = len(df)
    df = df.drop_duplicates()
    print(f"Removed {before_rows - len(df)} duplicate rows")

    # Step 2: Handling missing values
    print("\n-- Handling missing values --")
    missing_before = df.isnull().sum()
    missing_cols = missing_before[missing_before > 0]

    if not missing_cols.empty:
        print("Columns with missing values:")
        for col, count in missing_cols.items():
            print(f"  - {col}: {count}")
    else:
        print("No missing values found")

    # Find date-like columns
    date_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]

    # Handling missing values:- In this we are dropping the row which do not have a CustomerID
    for col in df.columns:
        missing_count = df[col].isnull().sum()
        if missing_count == 0:
            continue

        # Drop missing row which have missing customerID
        if 'customer' in col.lower() and 'id' in col.lower():
            prev_len = len(df)
            df = df.dropna(subset=[col])
            print(f"Dropped {prev_len - len(df)} rows due to missing {col}")

        # Skip date column handling for now we are  handling it below separately
        elif col in date_cols:
            continue

        # Numeric columns – fill with median
        elif df[col].dtype in ['float64', 'int64']:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"Filled {missing_count} missing values in '{col}' using median")

        # Description – fill with placeholder in Processes_output.csv you will not see 'UnKnown Product', because that row has missing customer ID and will be drop
        elif 'description' in col.lower():
            df[col] = df[col].fillna('Unknown Product')
            print(f"Missing '{col}' filled with 'Unknown Product'")

        # Other categorical – use mode
        else:
            mode_val = df[col].mode()[0] if not df[col].mode().empty else 'Unknown'
            df[col] = df[col].fillna(mode_val)
            print(f"Filled '{col}' with '{mode_val}'")

    # Step 3: Converingt date columns
    print("\n-- Converting date columns --")
    for col in date_cols:
        try:
            df[col] = pd.to_datetime(df[col], format='%m/%d/%Y %H:%M', errors='coerce')
            nat_count = df[col].isna().sum()

            # If conversion fails, we are going to use previous
            if nat_count > 0:
                fallback_date = df[col].min() if pd.notna(df[col].min()) else pd.Timestamp('2010-01-01')
                df[col] = df[col].fillna(fallback_date)
                print(f"{col}: Conversion had {nat_count} NaT values → replaced with {fallback_date}")

            print(f"{col}: Converted to datetime")

        except Exception as e:
            print(f"Error converting {col}: {e}")

    # Step 4: Exporting the processed data into the recommended file format for csv and parquet
    print("\n-- Exporting data --")
    csv_file = 'processed_output.csv'
    parquet_file = 'processed_output.parquet'

    try:
        df.to_csv(csv_file, index=False, date_format='%Y-%m-%d %H:%M:%S')
        print(f"Saved processed data to {csv_file}")
    except Exception:
        alt_file = f"processed_output_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(alt_file, index=False)
        print(f"Default CSV failed, saved as {alt_file}")

    try:
        df.to_parquet(parquet_file, index=False, engine='pyarrow', compression='snappy')
        print(f"Saved Parquet file: {parquet_file}")
    except Exception as e:
        print(f"Error saving Parquet: {e}")

    print("\nProcessing complete.")
    print(f"Final rows: {len(df)}")
    print("="*50)

    return df


if __name__ == "__main__":
    if os.path.exists('data/raw.csv'):
        process_data('data/raw.csv')
    else:
        print("Error: data/raw.csv not found. Please add input file.")
