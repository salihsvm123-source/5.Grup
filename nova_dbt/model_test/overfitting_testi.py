import duckdb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score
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

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

pipe = Pipeline([
    ("prep", preprocessor),
    ("clf", RandomForestClassifier(n_estimators=200, random_state=42)),
])

pipe.fit(X_train, y_train)
train_pred = pipe.predict(X_train)
test_pred = pipe.predict(X_test)

print("=== OVERFITTING TESTİ ===")
print(f"Accuracy -> Train: {accuracy_score(y_train, train_pred):.4f} | Test: {accuracy_score(y_test, test_pred):.4f}")
print(f"F1-Score -> Train: {f1_score(y_train, train_pred, average='weighted', zero_division=0):.4f} | Test: {f1_score(y_test, test_pred, average='weighted', zero_division=0):.4f}")