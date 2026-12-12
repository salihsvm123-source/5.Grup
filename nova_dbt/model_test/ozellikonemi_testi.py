import duckdb
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

con = duckdb.connect("yerel.duckdb", read_only=True)
df = con.execute("SELECT * FROM mart_siparis_ozellikleri").df()
con.close()

target = "yuksek_karli"
feature_cols = [c for c in df.columns if c not in [target, "siparis_id"]]
X, y = df[feature_cols], df[target]

cat_cols = X.select_dtypes(include=["object", "category", "string"]).columns.tolist()
num_cols = [c for c in feature_cols if c not in cat_cols]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), num_cols),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols),
    ]
)

X_train, _, y_train, _ = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

pipe = Pipeline([
    ("prep", preprocessor),
    ("clf", RandomForestClassifier(n_estimators=200, random_state=42)),
])

pipe.fit(X_train, y_train)

feature_names = pipe.named_steps["prep"].get_feature_names_out()
importances = pipe.named_steps["clf"].feature_importances_

fi_df = (
    pd.DataFrame({"Ozellik": feature_names, "Onem": importances})
    .sort_values(by="Onem", ascending=False)
    .head(10)
)

print("=== ÖZELLİK ÖNEMİ TESTİ (İLK 10) ===")
print(fi_df.to_string(index=False))