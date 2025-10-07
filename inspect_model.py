import pickle

# Inspect the pickle file
with open('dataframe (1).pkl', 'rb') as f:
    data = pickle.load(f)

print(f"Type: {type(data)}")
print(f"Shape: {data.shape if hasattr(data, 'shape') else 'N/A'}")

if hasattr(data, 'keys'):
    print(f"Keys: {list(data.keys())}")
elif hasattr(data, 'columns'):
    print(f"Columns: {list(data.columns)}")
    print(f"First few rows:\n{data.head()}")

print(f"\nData preview:\n{data}")
