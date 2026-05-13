import pandas as pd


def load_and_preprocess(filepath):
    df = pd.read_csv(filepath)

    df.columns = df.columns.str.strip().str.lower()

    if 'date' not in df.columns or 'sales' not in df.columns:
        raise ValueError("CSV must contain 'date' and 'sales' columns")

    df = df[['date', 'sales']].copy()
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['sales'] = pd.to_numeric(df['sales'], errors='coerce')

    df = df.dropna(subset=['date'])
    if df.empty:
        raise ValueError("CSV does not contain any valid date rows")

    df = df.sort_values(by='date')
    df['sales'] = df['sales'].ffill().bfill()

    if df['sales'].isna().any():
        raise ValueError("CSV does not contain any valid sales values")

    if (df['sales'] < 0).any():
        raise ValueError("Sales values cannot be negative")

    # Group by date first to handle multiple sales on the same day
    df = df.groupby('date', as_index=False)['sales'].sum()
    
    # Resample to daily frequency to ensure no missing days
    df = df.set_index('date').resample('D').sum().reset_index()

    return df
