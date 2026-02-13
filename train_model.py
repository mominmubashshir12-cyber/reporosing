from pykeen.pipeline import pipeline
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE
import torch
import os

# Paths
base_dir = os.path.dirname(os.path.abspath(__file__))
triples_path = os.path.join(base_dir, 'data', 'drug_disease_triples.tsv')
models_dir = os.path.join(base_dir, 'models')
os.makedirs(models_dir, exist_ok=True)

print(f"Loading triples from {triples_path}...")

# Load triples
tf = TriplesFactory.from_path(
    triples_path,
    create_inverse_triples=True  # Important for KGE performance
)

print(f"Loaded {tf.num_triples} triples.")
print(f"Entities: {tf.num_entities}")
print(f"Relations: {tf.num_relations}")

# Split data (80/10/10)
training, testing, validation = tf.split([0.8, 0.1, 0.1], random_state=42)

print("Starting training (RotatE)...")

# Train model
result = pipeline(
    model='RotatE',
    training=training,
    testing=testing,
    validation=validation,
    training_kwargs=dict(num_epochs=20, batch_size=32),  # Reduced epochs for quicker feedback
    optimizer_kwargs=dict(lr=1.0e-3),
    evaluation_kwargs=dict(batch_size=16),
    random_seed=42,
    device='cpu',
    result_tracker='console', # Print progress to console
)

# Save model
model_path = os.path.join(models_dir, 'rotate_model')
result.save_to_directory(model_path)

print(f"Training finished!")
print(f"MRR: {result.metric_results.get_metric('mrr'):.4f}")
print(f"Hits@1: {result.metric_results.get_metric('hits@1'):.4f}")
print(f"Hits@10: {result.metric_results.get_metric('hits@10'):.4f}")
print(f"Model saved to {model_path}")
