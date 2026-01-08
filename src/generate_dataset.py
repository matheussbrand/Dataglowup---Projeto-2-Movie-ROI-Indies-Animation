import pandas as pd
import numpy as np

# Load raw data
df = pd.read_csv("../data/raw/tmdb_movies.csv")

# Keep only valid financial data
df = df[(df['budget'] > 0) & (df['revenue'] > 0)]

# Year
df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

# Main genre
df['main_genre'] = df['genres'].apply(
    lambda x: x.split('|')[0] if isinstance(x, str) else None
)

# Film type classification
df['film_type'] = np.where(
    df['budget'] <= 10_000_000, 'Indie',
    np.where(df['main_genre'] == 'Animation', 'Animation', 'Other')
)

# KPIs
df['profit'] = df['revenue'] - df['budget']
df['roi_percent'] = (df['profit'] / df['budget']) * 100
df['break_even'] = df['revenue'] / df['budget']

# Remove extreme noise
df = df[df['roi_percent'] < 5000]

# Final columns
final_df = df[
    [
        'original_title',
        'year',
        'budget',
        'revenue',
        'profit',
        'roi_percent',
        'break_even',
        'film_type',
        'main_genre'
    ]
]

# Export
final_df.to_csv(
    "../data/processed/movies_roi_clean.csv",
    index=False
)

print("✅ Dataset final gerado com sucesso!")
