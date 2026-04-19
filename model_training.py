import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from logger import get_logger

logger = get_logger(__name__)

def train_and_save_model(data_path="large_spam_dataset.csv"):
    logger.info(f"Initializing high-accuracy model training from {data_path}.")
    
    if not os.path.exists(data_path):
        logger.error(f"Dataset file {data_path} not found. Please run generate_large_dataset.py first.")
        return

    df = pd.read_csv(data_path)
    X = df['comment']
    y = df['is_spam']
    
    # Large test size for robust evaluation
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    # ngram_range=(1, 2) allows the model to learn 2-word phrases like "free followers"
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', lowercase=True, ngram_range=(1, 2))),
        ('clf', LogisticRegression(random_state=42, class_weight='balanced'))
    ])
    
    logger.info("Training full-scale model...")
    pipeline.fit(X_train, y_train)
    
    score = pipeline.score(X_test, y_test)
    logger.info(f"Training Complete. Verified Accuracy: {score*100:.2f}%")
    
    # Ensure models directory exists
    os.makedirs('models', exist_ok=True)
    
    model_path = 'models/spam_model.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(pipeline, f)
        
    logger.info(f"High-accuracy model successfully saved to {model_path}.")

if __name__ == "__main__":
    train_and_save_model()
