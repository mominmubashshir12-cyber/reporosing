import pandas as pd
import numpy as np
import pickle
import os
from sklearn.model_selection import train_test_split
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import RANDOM_SEED, RF_N_ESTIMATORS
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
        
    def preprocess_data_train(self, X_train: pd.DataFrame, X_test: pd.DataFrame, y_train: pd.Series, y_test: pd.Series) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns
        categorical_cols = X_train.select_dtypes(exclude=[np.number]).columns
        
        if not numeric_cols.empty:
            X_train_num = pd.DataFrame(self.imputer.fit_transform(X_train[numeric_cols]), columns=numeric_cols, index=X_train.index)
            X_test_num = pd.DataFrame(self.imputer.transform(X_test[numeric_cols]), columns=numeric_cols, index=X_test.index)
            X_train.update(X_train_num)
            X_test.update(X_test_num)
            
        if not categorical_cols.empty:
            X_train = X_train.drop(columns=categorical_cols)
            X_test = X_test.drop(columns=categorical_cols)
            
        self.feature_columns = X_train.columns.tolist()
            
        X_train_scaled = pd.DataFrame(self.scaler.fit_transform(X_train), columns=X_train.columns, index=X_train.index)
        X_test_scaled = pd.DataFrame(self.scaler.transform(X_test), columns=X_test.columns, index=X_test.index)
        
        if y_train.dtype == 'object' or y_train.dtype.name == 'category':
            y_train_encoded = pd.Series(self.label_encoder.fit_transform(y_train), index=y_train.index)
            y_test_encoded = pd.Series(self.label_encoder.transform(y_test), index=y_test.index)
        else:
            y_train_encoded = y_train
            y_test_encoded = y_test
            
        return X_train_scaled, X_test_scaled, y_train_encoded, y_test_encoded

    def train(self, df: pd.DataFrame, target_col: str, model_type: str = "Random Forest", params: Dict = None) -> Dict[str, Any]:
        try:
            self.target_column = target_col
            X = df.drop(columns=[target_col])
            y = df[target_col]
            
            # SPLIT FIRST to prevent data leakage
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RANDOM_SEED)
            
            # THEN PREPROCESS
            X_train, X_test, y_train, y_test = self.preprocess_data_train(X_train, X_test, y_train, y_test)
            # Initialize model
            if model_type == "Random Forest":
                n_estimators = params.get('n_estimators', 100) if params else 100
                max_depth = params.get('max_depth', None) if params else None
                self.model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=RANDOM_SEED)
            elif model_type == "Gradient Boosting":
                 self.model = GradientBoostingClassifier(random_state=RANDOM_SEED)
            elif model_type == "Logistic Regression":
                self.model = LogisticRegression(random_state=RANDOM_SEED)
            else:
                return {'error': f"Unknown model type: {model_type}"}
                
            # Train
            self.model.fit(X_train, y_train)
            
            # Predict
            y_pred = self.model.predict(X_test)
            try:
                y_prob = self.model.predict_proba(X_test)[:, 1]
            except Exception:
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
            
        except Exception:
            raise  # FIXED: Do not swallow exceptions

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
