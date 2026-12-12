import duckdb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold, cross_validate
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

pipe = Pipeline([
    ("prep", preprocessor),
    ("clf", RandomForestClassifier(n_estimators=200, random_state=42)),
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scoring = {
    "acc": "accuracy",
    "f1": "f1_weighted",
    "prec": "precision_weighted",
    "rec": "recall_weighted",
}

results = cross_validate(pipe, X, y, cv=cv, scoring=scoring)

print("=== ÇAPRAZ DOĞRULAMA TESTİ (5-FOLD) ===")
for key, label in [("test_acc", "Accuracy"), ("test_f1", "F1-Score"), ("test_prec", "Precision"), ("test_rec", "Recall")]:
    vals = results[key]
    print(f"{label:10s} -> Ortalama: {vals.mean():.4f} (+/- {vals.std():.4f})")