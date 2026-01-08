import pandas as pd

def calculate_kpis(df):
    df['profit'] = df['revenue'] - df['budget']
    df['roi_percent'] = (df['profit'] / df['budget']) * 100
    df['break_even'] = df['revenue'] / df['budget']

    return df

if __name__ == "__main__":
    df = pd.read_csv("data/processed/movies_clean.csv")
    df_kpi = calculate_kpis(df)

    # Remove outliers absurdos (ruído)
    df_kpi = df_kpi[df_kpi['roi_percent'] < 5000]

    df_kpi.to_csv("data/processed/movies_roi_clean.csv", index=False)
