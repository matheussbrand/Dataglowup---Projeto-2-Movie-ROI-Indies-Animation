import pandas as pd
import numpy as np

def clean_movies(df):
    # Remove dados inválidos
    df = df[(df['budget'] > 0) & (df['revenue'] > 0)]

    # Ano
    df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

    # Gênero principal
    df['main_genre'] = df['genres'].apply(
        lambda x: x.split('|')[0] if isinstance(x, str) else None
    )

    # Classificação estratégica
    df['film_type'] = np.where(
        df['budget'] <= 10_000_000, 'Indie',
        np.where(df['main_genre'] == 'Animation', 'Animation', 'Other')
    )

    return df

if __name__ == "__main__":
    df = pd.read_csv("data/raw/tmdb_movies.csv")
    df_clean = clean_movies(df)
    df_clean.to_csv("data/processed/movies_clean.csv", index=False)
