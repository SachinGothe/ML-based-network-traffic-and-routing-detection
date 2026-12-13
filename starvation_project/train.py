# Step 5: train Random Forest  (run: python3 train.py)
import pandas as pd
import joblib
import matplotlib
matplotlib.use('Agg')
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, ConfusionMatrixDisplay)

d = pd.read_csv('dataset.csv')
features = ['is_udp', 'mbps', 'prev_mbps', 'total_mbps', 'jain']
X, y = d[features], d['starved_next']

# 80/20 split by run, so the test set holds runs the model never saw
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
tr, te = next(gss.split(X, y, groups=d['run']))
Xtr, Xte, ytr, yte = X.iloc[tr], X.iloc[te], y.iloc[tr], y.iloc[te]

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(Xtr, ytr)
pred = model.predict(Xte)

print('Train rows:', len(Xtr), ' Test rows:', len(Xte))
print('Accuracy :', round(accuracy_score(yte, pred), 3))
print('Precision:', round(precision_score(yte, pred, zero_division=0), 3))
print('Recall   :', round(recall_score(yte, pred, zero_division=0), 3))
print('F1-score :', round(f1_score(yte, pred, zero_division=0), 3))
print('Confusion matrix:\n', confusion_matrix(yte, pred))
print('Feature importance:')
for f, v in sorted(zip(features, model.feature_importances_), key=lambda t: -t[1]):
    print('  ', f, round(v, 3))

ConfusionMatrixDisplay.from_predictions(yte, pred).figure_.savefig('confusion_matrix.png')
joblib.dump(model, 'starvation_model.pkl')
print('Saved starvation_model.pkl and confusion_matrix.png')
