import pandas as pd

df = pd.read_csv("datasets/chat_keywords.csv")
print(df.head())
print("Columns:", df.columns.tolist())
