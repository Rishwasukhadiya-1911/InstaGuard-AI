"""
spam_detector.py
----------------
NLP-based spam detection using TF-IDF + Logistic Regression.
Trained on an enriched internal dataset with keyword-based probability boosting
for reliable real-time inference without external dependencies.
"""

import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.calibration import CalibratedClassifierCV


class SpamDetector:
    """
    TF-IDF + Logistic Regression spam detection pipeline.
    Includes keyword-based probability boosting for high-confidence patterns.
    """

    SPAM_KEYWORDS = [
        "click this link", "win a free", "earn money", "work from home",
        "crypto", "bitcoin", "altcoin", "investment", "doubl", "trading signals",
        "buy followers", "buy likes", "follow for follow", "f4f", "l4l",
        "link in bio", "giveaway", "cashapp", "venmo", "dm me", "dm for",
        "sugar daddy", "sugar mommy", "allowance", "hot singles", "singles in your area",
        "telegram", "make money", "100x", "to the moon", "guaranteed profit",
        "passive income", "financial freedom", "residual income", "get paid",
        "free iphone", "gift card", "prize", "congratulations you won",
        "act now", "limited time", "exclusive offer",
    ]

    HAM_SIGNALS = [
        "tutorial", "how to", "review", "photography", "artwork", "recipe",
        "happy birthday", "congrats", "love this", "so beautiful", "great photo",
        "interesting", "well said", "i agree", "thank you", "thanks for sharing",
    ]

    # Training data: (text, label)  — 1 = Spam, 0 = Ham
    _TRAINING_DATA = [
        # --- SPAM ---
        ("Click this link to win a free iPhone!", 1),
        ("Earn $5000 a week working from home, DM me", 1),
        ("Check out my crypto trading signals telegram group", 1),
        ("Buy followers and likes cheap here", 1),
        ("Hot singles in your area, click my bio", 1),
        ("Follow me for follow back instantly!!!", 1),
        ("Bitcoin investment doubled my income!!! 🚀", 1),
        ("Message me for a sugar daddy relationship allowance", 1),
        ("Free giveaway, click the link in bio!!!", 1),
        ("Invest in this new altcoin it's going to the moon!", 1),
        ("cashapp me for blessings", 1),
        ("Send me a DM to get paid today", 1),
        ("Make $3000/day with this simple trick", 1),
        ("Join my Telegram for exclusive crypto signals", 1),
        ("100x your money guaranteed! DM now", 1),
        ("Get paid just to post on Instagram", 1),
        ("I lost 30lbs in 2 weeks with this supplement, link in bio", 1),
        ("Congratulations you have been selected for a prize", 1),
        ("Only 3 spots left! Act now for financial freedom", 1),
        ("Click here for free gift card no survey", 1),
        ("Want passive income? DM me now", 1),
        ("Limited time offer: 1000 followers for $5", 1),
        ("Buy real Instagram likes cheap", 1),
        ("f4f l4l follow back guaranteed", 1),
        ("Best investment of 2024, DM me for details", 1),
        ("Sugar mommy looking for young men DM me", 1),
        ("Residual income opportunity, serious inquiries only", 1),
        ("FREE MONEY, just venmo me and I'll return double", 1),
        ("Exclusive adult content, click link in bio 🔞", 1),
        ("I make $500/hour online, I'll teach you how", 1),
        ("New airdrop! Claim your free tokens now", 1),
        ("Work 2 hours a day make $10,000 a month", 1),

        # --- HAM ---
        ("This photo looks amazing, great lighting!", 0),
        ("Can't wait to visit this place next summer.", 0),
        ("I completely agree with your point here.", 0),
        ("Does anyone know the name of this song?", 0),
        ("Happy birthday! Hope you have a wonderful day.", 0),
        ("This tutorial helped me a lot, thanks!", 0),
        ("Beautiful dog, what breed is it?", 0),
        ("Where did you buy that jacket?", 0),
        ("I've been using this app for a week and I love it.", 0),
        ("Looking forward to your next video.", 0),
        ("This sunset is absolutely gorgeous!", 0),
        ("Your artwork is so inspiring, keep it up!", 0),
        ("I tried this recipe and it was delicious.", 0),
        ("What camera do you use for your photos?", 0),
        ("Congrats on 10k followers, well deserved!", 0),
        ("I really enjoyed reading this, very informative.", 0),
        ("Love the color palette in this design.", 0),
        ("Can you share the workout routine?", 0),
        ("Your travel content is my favourite on here.", 0),
        ("Thank you for sharing this perspective.", 0),
        ("Finally someone explained this clearly.", 0),
        ("This made my day, so wholesome!", 0),
        ("What city is this? It looks beautiful.", 0),
        ("I've been following your journey for years!", 0),
        ("Great point, I hadn't thought about it that way.", 0),
        ("The editing on this video is next level.", 0),
        ("Your writing style is so engaging.", 0),
        ("I learned so much from this post!", 0),
        ("This is exactly what I needed to hear today.", 0),
        ("How long did this project take you?", 0),
    ]

    def __init__(self):
        self.pipeline = Pipeline([
            (
                "tfidf",
                TfidfVectorizer(
                    stop_words="english",
                    max_features=3000,
                    ngram_range=(1, 2),   # unigrams + bigrams for better phrase capture
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    random_state=42,
                    class_weight="balanced",
                    max_iter=1000,
                    C=1.0,
                ),
            ),
        ])
        self._train()

    def _train(self):
        texts = [d[0] for d in self._TRAINING_DATA]
        labels = [d[1] for d in self._TRAINING_DATA]
        self.pipeline.fit(texts, labels)

    def analyze(self, text: str) -> float:
        """
        Returns spam probability (0–100).
        Combines ML model output with keyword-based boosting.
        """
        if not text or not text.strip():
            return 0.0

        cleaned = self._clean(text)
        ml_prob = float(self.pipeline.predict_proba([cleaned])[0][1])

        # Keyword boosting
        text_lower = text.lower()
        keyword_hits = sum(1 for kw in self.SPAM_KEYWORDS if kw in text_lower)
        ham_hits = sum(1 for h in self.HAM_SIGNALS if h in text_lower)

        boost = min(keyword_hits * 0.08, 0.35)   # max +35 percentage points
        penalty = min(ham_hits * 0.05, 0.20)      # ham signals reduce probability

        final_prob = ml_prob + boost - penalty
        final_prob = max(0.0, min(1.0, final_prob))

        return round(final_prob * 100, 2)

    @staticmethod
    def _clean(text: str) -> str:
        """Basic text normalisation."""
        text = re.sub(r"http\S+|www\S+", " URL ", text)
        text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip().lower()
        return text
