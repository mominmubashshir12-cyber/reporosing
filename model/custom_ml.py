import os
import sys
import pickle
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import streamlit as st

from config import RANDOM_SEED, RF_N_ESTIMATORS, logger


class CustomMLPipeline:
    """
    A reusable Machine Learning pipeline class wrapping scikit-learn models.

    This class handles the end-to-end process including data preprocessing
    (imputation and scaling via scikit-learn Pipeline), model training,
    and metric evaluation.
    """

    def __init__(self) -> None:
        """Initialize the ML pipeline with default preprocessing components."""
        self.model: Optional[Pipeline] = None
        self.label_encoder = LabelEncoder()
        self.feature_columns: list = []
        self.target_column: Optional[str] = None

    def _build_preprocessor(self, numeric_features: list) -> ColumnTransformer:
        """
        Build a scikit-learn ColumnTransformer for preprocessing.
        
        Args:
            numeric_features (list): List of numeric column names to be imputed and scaled.

        Returns:
            ColumnTransformer: A configured preprocessor step.
        """
        numeric_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='mean')),
            ('scaler', StandardScaler())
        ])

        preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, numeric_features)
            ],
            remainder='drop'  # Drop non-numeric (categorical) features for this prototype
        )
        return preprocessor

    def train(self, df: pd.DataFrame, target_col: str, model_type: str = "Random Forest", params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Train a model and return evaluation metrics.
        
        Args:
            df (pd.DataFrame): The input dataset containing features and target.
            target_col (str): The name of the target column.
            model_type (str, optional): The algorithm to use. Defaults to "Random Forest".
            params (Dict, optional): Hyperparameters for the model.
            
        Raises:
            Exception: If training fails.
            
        Returns:
            Dict[str, Any]: Dictionary containing status and metrics.
        """
        try:
            logger.info(f"Starting training for {model_type} on target '{target_col}'.")
            self.target_column = target_col

            X = df.drop(columns=[target_col])
            y = df[target_col]
            
            # Determine column types
            numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
            categorical_cols = X.select_dtypes(exclude=[np.number]).columns.tolist()

            if categorical_cols:
                logger.warning(f"Dropping categorical columns: {categorical_cols}")
            
            self.feature_columns = numeric_cols

            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=RANDOM_SEED
            )

            # Encode target
            if y_train.dtype == 'object' or y_train.dtype.name == 'category':
                y_train_encoded = self.label_encoder.fit_transform(y_train)
                y_test_encoded = self.label_encoder.transform(y_test)
            else:
                y_train_encoded = y_train.values
                y_test_encoded = y_test.values

            # Initialize base classifier
            clf = None
            if model_type == "Random Forest":
                n_estimators = params.get('n_estimators', RF_N_ESTIMATORS) if params else RF_N_ESTIMATORS
                max_depth = params.get('max_depth', None) if params else None
                clf = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=RANDOM_SEED, n_jobs=-1)
            elif model_type == "Gradient Boosting":
                 clf = GradientBoostingClassifier(random_state=RANDOM_SEED)
            elif model_type == "Logistic Regression":
                clf = LogisticRegression(random_state=RANDOM_SEED)
            else:
                logger.error(f"Unknown model type requested: {model_type}")
                return {'error': f"Unknown model type: {model_type}"}

            # Build full pipeline
            preprocessor = self._build_preprocessor(numeric_cols)
            self.model = Pipeline(steps=[
                ('preprocessor', preprocessor),
                ('classifier', clf)
            ])
                
            # Train model
            logger.info("Fitting the scikit-learn Pipeline...")
            self.model.fit(X_train, y_train_encoded)
            
            # Predict and evaluate
            y_pred = self.model.predict(X_test)
            try:
                y_prob = self.model.predict_proba(X_test)[:, 1]
            except Exception:
                y_prob = None
                
            metrics = {
                'accuracy': accuracy_score(y_test_encoded, y_pred),
                'precision': precision_score(y_test_encoded, y_pred, average='weighted', zero_division=0),
                'recall': recall_score(y_test_encoded, y_pred, average='weighted', zero_division=0),
                'f1': f1_score(y_test_encoded, y_pred, average='weighted', zero_division=0)
            }
            
            if y_prob is not None and len(np.unique(y_test_encoded)) == 2:
                metrics['auc_roc'] = roc_auc_score(y_test_encoded, y_prob)
                
            logger.info(f"Training completed successfully. Metrics: {metrics}")
            return {'metrics': metrics, 'status': 'success'}
            
        except Exception as e:
            logger.exception("An error occurred during training.")
            raise e

    def save_model(self, filepath: str) -> bool:
        """
        Save the trained pipeline.

        Args:
            filepath (str): The destination path.

        Returns:
            bool: True if successful, False otherwise.
        """
        if self.model:
            with open(filepath, 'wb') as f:
                pickle.dump(self, f)
            logger.info(f"Model saved to {filepath}")
            return True
        logger.warning("No model to save.")
        return False
    
    @staticmethod
    def load_model(filepath: str) -> 'CustomMLPipeline':
        """
        Load a trained pipeline from disk.

        Args:
            filepath (str): Path to the saved model.

        Returns:
            CustomMLPipeline: The loaded pipeline instance.
        """
        with open(filepath, 'rb') as f:
            obj = pickle.load(f)
        logger.info(f"Model loaded from {filepath}")
        return obj


# Global instance for app usage
_ml_pipeline = CustomMLPipeline()

@st.cache_resource
def get_ml_pipeline() -> CustomMLPipeline:
    """Retrieve the global ML pipeline instance."""
    return _ml_pipeline
