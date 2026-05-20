# %% [markdown]
# # 02 — Readmission Risk Model
#
# Train and compare three models (logistic regression, random forest, XGBoost)
# for predicting 30-day hospital readmission. Interpret the best with SHAP.

# %% Imports
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, classification_report
import xgboost as xgb
import shap
import matplotlib.pyplot as plt

# %% Load + split
df = pd.read_parquet('data/staged/encounters.parquet')

features_num = ['age_midpoint', 'time_in_hospital', 'num_lab_procedures', 'num_medications']
features_cat = ['gender', 'race', 'diag_1_chapter', 'diag_2_chapter', 'diag_3_chapter']
target = 'readmit_30d'

X = df[features_num + features_cat]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train: {len(X_train):,}  Test: {len(X_test):,}  Readmit rate: {y.mean():.3f}")

# %% Preprocessor
preprocessor = ColumnTransformer([
    ('cat', OneHotEncoder(handle_unknown='ignore'), features_cat),
    ('num', 'passthrough', features_num),
])

# %% Train three models
models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, class_weight='balanced'),
    'Random Forest': RandomForestClassifier(
        n_estimators=200, class_weight='balanced', n_jobs=-1, random_state=42
    ),
    'XGBoost': xgb.XGBClassifier(
        n_estimators=200, max_depth=5, scale_pos_weight=10, eval_metric='auc'
    ),
}

results = {}
for name, clf in models.items():
    pipe = Pipeline([('prep', preprocessor), ('clf', clf)])
    pipe.fit(X_train, y_train)
    proba = pipe.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, proba)
    results[name] = {'pipe': pipe, 'auc': auc, 'proba': proba}
    print(f"{name:24s}  AUC = {auc:.4f}")

# %% SHAP interpretation of XGBoost
xgb_pipe = results['XGBoost']['pipe']
X_test_trans = xgb_pipe.named_steps['prep'].transform(X_test)
feature_names = xgb_pipe.named_steps['prep'].get_feature_names_out()

explainer = shap.TreeExplainer(xgb_pipe.named_steps['clf'])
shap_values = explainer.shap_values(X_test_trans[:500])

shap.summary_plot(shap_values, X_test_trans[:500], feature_names=feature_names, plot_type='bar', show=False)
plt.tight_layout()
plt.savefig('docs/shap_summary.png', dpi=100, bbox_inches='tight')
plt.show()

# %% Classification report at default threshold
best = max(results, key=lambda k: results[k]['auc'])
print(f"\nBest model: {best}")
preds = (results[best]['proba'] > 0.5).astype(int)
print(classification_report(y_test, preds))
