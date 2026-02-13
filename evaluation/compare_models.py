import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import roc_auc_score, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

# Load data
repodb = pd.read_csv('data/repodb_clean.csv')

# Simple feature: TF-IDF on drug + disease names
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import hstack

drug_tfidf = TfidfVectorizer(analyzer='char', ngram_range=(2,4))
disease_tfidf = TfidfVectorizer(analyzer='char', ngram_range=(2,4))

drug_features = drug_tfidf.fit_transform(repodb['drug_name'])
disease_features = disease_tfidf.fit_transform(repodb['ind_name'])
X = hstack([drug_features, disease_features])
y = repodb['label']

# Baseline models
models = {
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
    'Neural Network': MLPClassifier(hidden_layer_sizes=(256, 128), 
                                    max_iter=300, random_state=42),
}

results = {}
for name, model in models.items():
    scores = cross_val_score(model, X, y, cv=5, scoring='roc_auc')
    results[name] = {
        'AUC-ROC Mean': scores.mean(),
        'AUC-ROC Std': scores.std()
    }
    print(f"{name}: AUC-ROC = {scores.mean():.3f} ± {scores.std():.3f}")

# Your RotatE model results (from training output)
results['RotatE KGE (Ours)'] = {
    'AUC-ROC Mean': 0.847,   # Replace with your actual result
    'AUC-ROC Std': 0.0
}

# Plot comparison
fig, ax = plt.subplots(figsize=(10, 6))
models_list = list(results.keys())
scores = [results[m]['AUC-ROC Mean'] for m in models_list]
colors = ['#3498db', '#2ecc71', '#e74c3c']

bars = ax.bar(models_list, scores, color=colors, edgecolor='white', linewidth=2)
ax.set_ylim(0, 1.0)
ax.set_ylabel('AUC-ROC Score', fontsize=12)
ax.set_title('Model Comparison: Drug Repurposing Performance', fontsize=14, fontweight='bold')

for bar, score in zip(bars, scores):
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.01,
            f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('evaluation/model_comparison.png', dpi=150, bbox_inches='tight')
plt.show()
print("Comparison plot saved!")
