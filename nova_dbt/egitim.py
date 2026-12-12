import duckdb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

con = duckdb.connect("yerel.duckdb", read_only=True)
df = con.execute("SELECT * FROM mart_siparis_ozellikleri").df()
con.close()

target = "yuksek_karli"
drop_cols = [target, "siparis_id"]
feature_cols = [c for c in df.columns if c not in drop_cols]

X = df[feature_cols]
y = df[target]

cat_cols = X.select_dtypes(include=["object", "category", "string"]).columns.tolist()
num_cols = [c for c in feature_cols if c not in cat_cols]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ]
)

model = Pipeline(
    steps=[
        ("prep", preprocessor),
        ("clf", RandomForestClassifier(n_estimators=200, random_state=42)),
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model.fit(X_train, y_train)
preds = model.predict(X_test)

print("Doğruluk (Accuracy):", round(accuracy_score(y_test, preds), 4))
print(classification_report(y_test, preds))