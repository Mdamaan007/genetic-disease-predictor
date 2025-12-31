import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import joblib

# 1. Load dataset
df = pd.read_csv("genetic_disease_dataset.csv")

# 2. Separate features and target label
X = df.drop("Disease", axis=1)
y = df["Disease"]

# 3. Feature Scaling (optional but improves model stability)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 4. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.20, random_state=42, stratify=y
)

# 5. Train Random Forest
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    class_weight="balanced"
)
model.fit(X_train, y_train)

# 6. Evaluation
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print(f"Accuracy: {accuracy * 100:.2f}%")
print("\nClassification Report:\n", classification_report(y_test, y_pred))
print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))

# 7. Save model + scaler for deployment
joblib.dump(model, "disease_predictor_model.pkl")
joblib.dump(scaler, "scaler.pkl")

print("\nModel saved as 'disease_predictor_model.pkl'")
print("Scaler saved as 'scaler.pkl'")

#---svm--- 

# import pandas as pd
# from sklearn.model_selection import train_test_split
# from sklearn.svm import SVC
# from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
# import joblib

# # 1. Load dataset
# df = pd.read_csv("genetic_disease_dataset.csv")

# # 2. Separate features and label
# X = df.drop("Disease", axis=1)
# y = df["Disease"]

# # 3. Train-test split
# X_train, X_test, y_train, y_test = train_test_split(
#     X, y, test_size=0.2, random_state=42
# )

# # 4. Train SVM model
# model = SVC(kernel="rbf", C=2, gamma="scale", probability=True)
# model.fit(X_train, y_train)

# # 5. Evaluate the model
# y_pred = model.predict(X_test)

# print("Accuracy:", accuracy_score(y_test, y_pred))
# print("\nClassification Report:\n", classification_report(y_test, y_pred))
# print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))

# # 6. Save model
# joblib.dump(model, "svm_disease_predictor.pkl")
# print("Model saved as 'svm_disease_predictor.pkl'")

# # train_model.py
# import pandas as pd
# from sklearn.model_selection import train_test_split, GridSearchCV
# from sklearn.tree import DecisionTreeClassifier, export_graphviz, plot_tree
# from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
# import joblib
# import matplotlib.pyplot as plt
# import os

# # 1. Load dataset
# df = pd.read_csv("genetic_disease_dataset.csv")

# # 2. Separate features and label
# X = df.drop("Disease", axis=1)
# y = df["Disease"]

# # 3. Train-test split
# X_train, X_test, y_train, y_test = train_test_split(
#     X, y, test_size=0.20, random_state=42, stratify=y
# )

# # 4. Quick hyperparameter search (to avoid extreme overfitting)
# param_grid = {
#     "max_depth": [3, 5, 7, 9, None],
#     "min_samples_split": [2, 5, 10],
#     "min_samples_leaf": [1, 2, 4]
# }

# dt = DecisionTreeClassifier(random_state=42)
# grid = GridSearchCV(dt, param_grid, cv=5, scoring="accuracy", n_jobs=-1, verbose=1)
# grid.fit(X_train, y_train)

# best_dt = grid.best_estimator_
# print("Best params:", grid.best_params_)

# # 5. Evaluate
# y_pred = best_dt.predict(X_test)
# acc = accuracy_score(y_test, y_pred)
# print(f"Decision Tree Accuracy: {acc * 100:.2f}%")
# print("\nClassification Report:\n", classification_report(y_test, y_pred))
# print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))

# # 6. Save model
# joblib.dump(best_dt, "dt_disease_predictor.pkl")
# print("Model saved as 'dt_disease_predictor.pkl'")

# # 7. OPTIONAL: export and save a plotted tree (PNG)
# # Only do this if feature count is reasonable (<=30) and classes manageable.
# try:
#     plt.figure(figsize=(20, 10))
#     plot_tree(
#         best_dt,
#         feature_names=X.columns,
#         class_names=[str(c) for c in best_dt.classes_],
#         filled=True,
#         rounded=True,
#         fontsize=8,
#     )
#     png_path = "decision_tree_visual.png"
#     plt.tight_layout()
#     plt.savefig(png_path, dpi=200)
#     plt.close()
#     if os.path.exists(png_path):
#         print(f"Decision tree visualization saved to {png_path}")
# except Exception as e:
#     print("Could not plot tree (too many features?). Error:", e)
