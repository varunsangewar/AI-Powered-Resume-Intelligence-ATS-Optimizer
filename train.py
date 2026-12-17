"""Train and compare resume category classifiers. Run: python train.py"""
import json
import re
import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from core import clean

# Job title words are removed so the model cannot simply read the answer.
TITLE_WORDS = r"\b(python|java|database|dba|network|systems?|web|front|project|security)\s+(developer|administrator|manager|analyst|engineer|end)\b"


def prepare(text):
    return re.sub(TITLE_WORDS, " ", clean(text))


def main():
     print("Loading data...", flush=True)
     df = pd.read_csv("data/resumes.csv").dropna().drop_duplicates("text")
     df["clean"] = df["text"].apply(prepare)
     x_train, x_test, y_train, y_test = train_test_split(
        df["clean"], df["category"], test_size=0.2, stratify=df["category"], random_state=42)

     models = {
        "Baseline (largest class)": DummyClassifier(),
        "Naive Bayes": MultinomialNB(),
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Linear SVM": LinearSVC(class_weight="balanced"),
        "Random Forest": RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42),
    }
     results, pipelines = [], {}
     for name, model in models.items():
        print("Training", name, flush=True)
        pipe = make_pipeline(TfidfVectorizer(stop_words="english", max_features=5000), model)
        cv = cross_val_score(pipe, x_train, y_train, cv=5, scoring="f1_macro").mean()
        pipelines[name] = pipe.fit(x_train, y_train)
        pred = pipe.predict(x_test)
        results.append({"model": name, "cv_f1": round(cv, 3),
                        "test_accuracy": round(accuracy_score(y_test, pred), 3),
                        "test_f1": round(f1_score(y_test, pred, average="macro"), 3)})

    # Choose by cross-validation, so the test set stays unseen.
     best = max(results, key=lambda r: r["cv_f1"])["model"]
     model = pipelines[best]
     labels = list(model.classes_)
     matrix = confusion_matrix(y_test, model.predict(x_test), labels=labels)
     joblib.dump(model, "model.joblib")
     with open("metrics.json", "w") as f:
        json.dump({"best": best, "results": results, "labels": labels,
                   "confusion": matrix.tolist(),
                   "report": classification_report(y_test, model.predict(x_test), output_dict=True)}, f, indent=2)
     print(pd.DataFrame(results).to_string(index=False), "\nSaved:", best)


if __name__ == "__main__":
    main()
