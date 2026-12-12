import duckdb
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# 1. Veriyi yükle
con = duckdb.connect("yerel.duckdb", read_only=True)
df = con.execute("SELECT * FROM mart_siparis_ozellikleri").df()
con.close()

target = "yuksek_karli"
drop_cols = [target, "siparis_id"]
feature_cols = [c for c in df.columns if c not in drop_cols]

X = df[feature_cols]
y = df[target]

# 2. Ön işleme hattı
cat_cols = X.select_dtypes(include=["object", "category", "string"]).columns.tolist()
num_cols = [c for c in feature_cols if c not in cat_cols]

num_pipe = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

cat_pipe = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe", OneHotEncoder(handle_unknown="ignore")),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", num_pipe, num_cols),
        ("cat", cat_pipe, cat_cols),
    ]
)

# 3. Eğitim ve test setini aynı koşullarla ayır
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 4. İki modeli tanımla
models = {
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
}

summary_rows = []

for name, clf in models.items():
    pipe = Pipeline(
        steps=[
            ("prep", preprocessor),
            ("clf", clf),
        ]
    )
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    rec = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    summary_rows.append(
        {
            "Model": name,
            "Accuracy": round(acc, 4),
            "Precision": round(prec, 4),
            "Recall": round(rec, 4),
            "F1-Score": round(f1, 4),
        }
    )

    print("=" * 60)
    print(f"MODEL: {name}")
    print("-" * 60)
    print("Karmaşıklık Matrisi (Confusion Matrix):")
    print(confusion_matrix(y_test, y_pred))
    print("\nSınıflandırma Raporu:")
    print(classification_report(y_test, y_pred, zero_division=0))

# 5. Özet karşılaştırma tablosu
summary_df = pd.DataFrame(summary_rows).sort_values(by="F1-Score", ascending=False)
print("=" * 60)
print("KARŞILAŞTIRMA ÖZETİ")
print("=" * 60)
print(summary_df.to_string(index=False))

best_model = summary_df.iloc[0]["Model"]
best_f1 = summary_df.iloc[0]["F1-Score"]
print(f"\nÖne çıkan en iyi model: {best_model} (F1-Score: {best_f1})")