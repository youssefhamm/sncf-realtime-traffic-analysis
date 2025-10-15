def check_nulls(df, cols):
    for col_name in cols:
        nulls = df.filter(df[col_name].isNull()).count()
        if nulls > 0:
            print(f"⚠️ {nulls} valeurs nulles dans {col_name}")
