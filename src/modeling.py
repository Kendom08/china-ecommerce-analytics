import json
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    roc_auc_score, average_precision_score, f1_score, precision_score,
    recall_score, accuracy_score, confusion_matrix,
)
from config import PROCESSED, FIGURES, MODELS, RANDOM_STATE

NUMERIC = ["revenue", "quantity", "age", "tenure_days"]
CATEGORICAL = ["category", "platform", "region", "payment", "channel", "gender", "brand"]
TARGET = "is_return"


def build_dataset():
    df = pd.read_csv(PROCESSED / "orders_enriched.csv", parse_dates=["purchase_date"])
    df["order_month"] = df["purchase_date"].dt.to_period("M")
    return df


def time_split(df):
    months = sorted(df["order_month"].unique())
    cutoff = months[int(len(months) * 0.8)]
    train = df[df["order_month"] < cutoff]
    test = df[df["order_month"] >= cutoff]
    return train, test, str(cutoff)


def make_preprocessor():
    num = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    cat = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=50)),
    ])
    return ColumnTransformer([("num", num, NUMERIC), ("cat", cat, CATEGORICAL)])


def evaluate(model, X, y):
    pred = model.predict(X)
    proba = model.predict_proba(X)[:, 1]
    return {
        "accuracy": round(accuracy_score(y, pred), 4),
        "precision": round(precision_score(y, pred, zero_division=0), 4),
        "recall": round(recall_score(y, pred, zero_division=0), 4),
        "f1": round(f1_score(y, pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y, proba), 4),
        "pr_auc": round(average_precision_score(y, proba), 4),
        "confusion_matrix": confusion_matrix(y, pred).tolist(),
    }


def run():
    df = build_dataset()
    train, test, cutoff = time_split(df)

    logreg = Pipeline([
        ("prep", make_preprocessor()),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE)),
    ])
    rf = Pipeline([
        ("prep", make_preprocessor()),
        ("clf", RandomForestClassifier(
            n_estimators=300, max_depth=8, class_weight="balanced",
            n_jobs=2, random_state=RANDOM_STATE,
        )),
    ])

    features = NUMERIC + CATEGORICAL
    logreg.fit(train[features], train[TARGET])
    rf.fit(train[features], train[TARGET])

    results = {
        "cutoff_month": cutoff,
        "train_size": int(len(train)),
        "test_size": int(len(test)),
        "train_positive_rate": round(float(train[TARGET].mean()), 4),
        "test_positive_rate": round(float(test[TARGET].mean()), 4),
        "logistic_regression": {
            "train": evaluate(logreg, train[features], train[TARGET]),
            "test": evaluate(logreg, test[features], test[TARGET]),
        },
        "random_forest": {
            "train": evaluate(rf, train[features], train[TARGET]),
            "test": evaluate(rf, test[features], test[TARGET]),
        },
    }

    rf_clf = rf.named_steps["clf"]
    prep = rf.named_steps["prep"]
    cat_features = prep.named_transformers_["cat"].named_steps["onehot"].get_feature_names_out(CATEGORICAL)
    feature_names = NUMERIC + list(cat_features)
    importances = pd.Series(rf_clf.feature_importances_, index=feature_names).sort_values(ascending=False).head(15)
    importances.to_csv(MODELS / "feature_importance.csv")

    fig, ax = plt.subplots(figsize=(9, 5.5))
    importances.sort_values().plot.barh(ax=ax, color="#2a9d8f")
    ax.set_title("退货风险 Top 15 驱动因素（随机森林）")
    ax.set_xlabel("重要性")
    fig.tight_layout()
    fig.savefig(FIGURES / "feature_importance.png", bbox_inches="tight")
    fig.savefig(FIGURES / "feature_importance.svg", bbox_inches="tight")
    plt.close(fig)

    test_pred = test[["order_id", TARGET]].copy()
    test_pred["prob_return"] = rf.predict_proba(test[features])[:, 1].round(4)
    test_pred.to_csv(MODELS / "test_predictions.csv", index=False)

    with open(MODELS / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run()
