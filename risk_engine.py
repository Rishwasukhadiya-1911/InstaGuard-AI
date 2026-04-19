"""
risk_engine.py
--------------
Hybrid risk scoring system combining ML spam probability with
rule-based behavioral signals to produce a 0–100 threat score.

Rules:
  - High following/follower ratio  → +30
  - High spam probability (>70%)   → +25
  - No biography                   → +10
  - No profile picture             → +10
  - Low engagement rate (<2%)      → +15
  - Bot-like engagement (likes but 0 followers) → +20
  - Random number username pattern → +10
  - Zero posts (new/fake account)  → +8
  - Very high following (>5000)    → +12
"""

import re
from typing import Tuple, List


def calculate_risk(
    username: str,
    followers: int,
    following: int,
    posts: int,
    average_likes: int,
    has_bio: bool,
    has_profile_pic: bool,
    spam_probability: float,
) -> Tuple[int, str, List[str]]:
    """
    Compute a hybrid risk score (0–100), status label, and human-readable reasons.

    Returns
    -------
    (risk_score, status, reasons)
        risk_score : int   → 0–100
        status     : str   → "Safe" | "Suspicious" | "High Risk"
        reasons    : list  → explanatory bullet strings
    """
    score: float = 0.0
    reasons: List[str] = []

    # ------------------------------------------------------------------ #
    # 1. Base score from ML spam probability (weighted at 30% max)
    # ------------------------------------------------------------------ #
    if spam_probability > 0:
        base = (spam_probability / 100) * 30
        score += base

    # ------------------------------------------------------------------ #
    # 2. Following / Follower ratio  (bot signal)
    # ------------------------------------------------------------------ #
    if followers == 0 and following > 200:
        score += 30
        reasons.append("Following many accounts with zero followers — classic bot pattern (+30)")
    elif following > 0 and followers > 0:
        ratio = following / followers
        if ratio > 10 and followers < 100:
            score += 35
            reasons.append(f"Extreme follow ratio {ratio:.1f}x (following/followers) (+35)")
        elif ratio > 5:
            score += 20
            reasons.append(f"High follow ratio {ratio:.1f}x detected (+20)")
        elif ratio > 3:
            score += 12
            reasons.append(f"Elevated follow ratio {ratio:.1f}x detected (+12)")

    # ------------------------------------------------------------------ #
    # 3. Spam probability threshold boost
    # ------------------------------------------------------------------ #
    if spam_probability > 75:
        score += 25
        reasons.append(f"ML model flagged high spam probability: {spam_probability:.1f}% (+25)")
    elif spam_probability > 55:
        score += 12
        reasons.append(f"Moderate spam signals detected: {spam_probability:.1f}% (+12)")

    # ------------------------------------------------------------------ #
    # 4. Profile completeness
    # ------------------------------------------------------------------ #
    if not has_bio:
        score += 12
        reasons.append("Profile has no biography — common fake account trait (+12)")

    if not has_profile_pic:
        score += 15
        reasons.append("Missing profile picture (+15)")

    # ------------------------------------------------------------------ #
    # 5. Engagement rate
    # ------------------------------------------------------------------ #
    if followers > 0:
        engagement_rate = average_likes / followers
        if engagement_rate < 0.01:
            score += 15
            reasons.append(
                f"Very low engagement rate: {engagement_rate:.2%} — "
                f"suggests bought/inactive followers (+15)"
            )
        elif engagement_rate < 0.02:
            score += 10
            reasons.append(f"Below-average engagement rate: {engagement_rate:.2%} (+10)")
    elif average_likes > 0:
        score += 20
        reasons.append("Account has likes but zero followers — likely bot/fake (+20)")

    # ------------------------------------------------------------------ #
    # 6. Zero posts
    # ------------------------------------------------------------------ #
    if posts == 0:
        score += 10
        reasons.append("Account has zero posts — possible throwaway or fake account (+10)")

    # ------------------------------------------------------------------ #
    # 7. Very high following count (mass-follow bots)
    # ------------------------------------------------------------------ #
    if following > 5000:
        score += 12
        reasons.append(f"Extremely high following count: {following:,} — mass-follow pattern (+12)")

    # ------------------------------------------------------------------ #
    # 8. Username numeric-pattern check
    # ------------------------------------------------------------------ #
    if re.search(r"\d{4,}", username):
        score += 10
        reasons.append("Username contains long numeric string — auto-generated name pattern (+10)")
    elif re.search(r"\d{3,}", username):
        score += 5
        reasons.append("Username contains numeric suffix — possible bot naming pattern (+5)")

    # ------------------------------------------------------------------ #
    # 9. Clamp and classify
    # ------------------------------------------------------------------ #
    final_score = int(min(max(round(score), 0), 100))

    # Force High Risk for the most extreme behavioral signals
    extreme_ratio = (following > 1000 and followers < 50)
    extreme_spam = spam_probability > 85
    no_profile = not has_bio and not has_profile_pic and posts == 0

    if extreme_ratio or extreme_spam or no_profile:
        final_score = max(final_score, 70)

    # Classify
    if final_score >= 60:
        status = "High Risk"
    elif final_score >= 30:
        status = "Suspicious"
    else:
        status = "Safe"

    if not reasons:
        reasons.append("No significant risk factors detected — account appears legitimate")

    return final_score, status, reasons
