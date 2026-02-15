import pandas as pd
import numpy as np
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from typing import Tuple, Dict, Any, Optional

class CustomMLPipeline:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.imputer = SimpleImputer(strategy='mean')
        self.feature_columns = []
        self.target_column = None
        
    def preprocess_data(self, df: pd.DataFrame, target_col: str) -> Tuple[pd.DataFrame, pd.Series]:
        """Preprocess data: handle missing values, encode targets, scale features."""
        self.target_column = target_col
        
        # Separate features and target
        X = df.drop(columns=[target_col])
        y = df[target_col]
        
        # Identify numeric vs categorical columns
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        categorical_cols = X.select_dtypes(exclude=[np.number]).columns
        
        # Handle numeric missing values
        if not numeric_cols.empty:
            X[numeric_cols] = self.imputer.fit_transform(X[numeric_cols])
            
        # Drop categorical for now (simplification for prototype)
        # In production, use OneHotEncoder
        if not categorical_cols.empty:
            print(f"⚠️ Dropping categorical columns: {list(categorical_cols)}")
            X = X.drop(columns=categorical_cols)
            
        self.feature_columns = X.columns.tolist()
            
        # Scale features
        X_scaled = pd.DataFrame(self.scaler.fit_transform(X), columns=X.columns)
        
        # Encode target if categorical
        if y.dtype == 'object' or y.dtype.name == 'category':
            y_encoded = self.label_encoder.fit_transform(y)
        else:
            y_encoded = y
            
        return X_scaled, y_encoded

    def train(self, df: pd.DataFrame, target_col: str, model_type: str = "Random Forest", params: Dict = None) -> Dict[str, Any]:
        """Train a model and return metrics."""
        try:
            X, y = self.preprocess_data(df, target_col)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Initialize model
            if model_type == "Random Forest":
                n_estimators = params.get('n_estimators', 100) if params else 100
                max_depth = params.get('max_depth', None) if params else None
                self.model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=42)
            elif model_type == "Gradient Boosting":
                 self.model = GradientBoostingClassifier(random_state=42)
            elif model_type == "Logistic Regression":
                self.model = LogisticRegression(random_state=42)
            else:
                return {'error': f"Unknown model type: {model_type}"}
                
            # Train
            self.model.fit(X_train, y_train)
            
            # Predict
            y_pred = self.model.predict(X_test)
            try:
                y_prob = self.model.predict_proba(X_test)[:, 1]
            except:
                y_prob = None
                
            # Metrics
            metrics = {
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
                'recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
                'f1': f1_score(y_test, y_pred, average='weighted', zero_division=0)
            }
            
            if y_prob is not None and len(np.unique(y_test)) == 2:
                metrics['auc_roc'] = roc_auc_score(y_test, y_prob)
                
            return {'metrics': metrics, 'status': 'success'}
            
        except Exception as e:
            return {'error': str(e), 'status': 'failed'}

    def save_model(self, filepath: str):
        """Save the trained pipeline."""
        if self.model:
            with open(filepath, 'wb') as f:
                pickle.dump(self, f)
            return True
        return False
    
    @staticmethod
    def load_model(filepath: str):
        """Load a trained pipeline."""
        with open(filepath, 'rb') as f:
            return pickle.load(f)

# Global instance for app usage
_ml_pipeline = CustomMLPipeline()

import streamlit as st

@st.cache_resource
def get_ml_pipeline():
    return _ml_pipeline
