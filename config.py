import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Base Paths ---
BASE_DIR = Path(__file__).parent.absolute()
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "model"
TRAINED_MODEL_DIR = MODEL_DIR / "trained_model"
TESTS_DIR = BASE_DIR / "tests"

# Create directories if they don't exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)
TRAINED_MODEL_DIR.mkdir(parents=True, exist_ok=True)

# --- Hyperparameters and Magic Numbers ---
RANDOM_SEED = 42
TRAIN_SPLIT = 0.8
VAL_SPLIT = 0.1
TEST_SPLIT = 0.1

# RotatE KGE Hyperparameters
ROTATE_EMBEDDING_DIM = 128
ROTATE_LEARNING_RATE = 0.001
ROTATE_EPOCHS = 300
ROTATE_BATCH_SIZE = 256
ROTATE_CHECKPOINT_FREQ = 50

# Default model params
RF_N_ESTIMATORS = 100

# --- API Keys and Secrets ---
# (Using os.getenv to pull from .env)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID", "")
NCBI_API_KEY = os.getenv("NCBI_API_KEY", "")


# --- Column Names and Constants ---
COL_DRUG_NAME = 'drug_name'
COL_DISEASE_NAME = 'ind_name'
COL_SMILES = 'smiles'

import logging
import random
import numpy as np


# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("DrugRepurAI")

# --- Reproducibility Setup ---
def set_global_seeds(seed: int = 42) -> None:
    """
    Set random seeds across Python, NumPy, and PyTorch for reproducibility.
    """
    import random
    import numpy as np
    import torch
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

set_global_seeds(RANDOM_SEED)
