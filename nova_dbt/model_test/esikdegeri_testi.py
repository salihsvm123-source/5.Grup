import duckdb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score, precision_score, recall_score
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
y_proba = pipe.predict_proba(X_test)[:, 1]

print("=== EŞİK DEĞERİ TESTİ ===")
for th in [0.3, 0.4, 0.5, 0.6, 0.7]:
    pred_th = (y_proba >= th).astype(int)
    p = precision_score(y_test, pred_th, zero_division=0)
    r = recall_score(y_test, pred_th, zero_division=0)
    f = f1_score(y_test, pred_th, zero_division=0)
    print(f"Eşik {th:.1f} -> Precision: {p:.4f} | Recall: {r:.4f} | F1: {f:.4f}")