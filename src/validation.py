"""Chronological train/validation/test split."""
def chronological_split(valid_target_df, train_ratio=0.70, validation_ratio=0.15):
    data = valid_target_df.sort_values("date").reset_index(drop=True)
    n = len(data)
    train_end = int(n * train_ratio)
    validation_end = int(n * (train_ratio + validation_ratio))
    return (data.iloc[:train_end].copy(),
            data.iloc[train_end:validation_end].copy(),
            data.iloc[validation_end:].copy())
