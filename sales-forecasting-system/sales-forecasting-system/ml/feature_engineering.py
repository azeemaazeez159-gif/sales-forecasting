import pandas as pd


def sales_rows_to_dataframe(rows):
    df = pd.DataFrame(rows)
    if df.empty:
        return df

    df = df.rename(columns={"sale_date": "date"})
    df["date"] = pd.to_datetime(df["date"])
    df["sales"] = pd.to_numeric(df["sales"])
    df = df.sort_values("date").set_index("date").resample("D").sum().reset_index()
    return df


def add_time_index(dataframe):
    df = dataframe.copy()
    first_date = df["date"].min()
    df["day_index"] = (df["date"] - first_date).dt.days
    return df
