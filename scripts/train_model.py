"""
Rail Madad AI - NLP Model Training Script
Run this once to generate the trained model files.
"""

import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

# ── Synthetic Training Data ──────────────────────────────────────────────────
DATA = [
    # Cleaning
    ("The toilet in coach B3 is very dirty and smells bad.", "Cleaning"),
    ("Washroom has no water and floor is filthy.", "Cleaning"),
    ("There is garbage all over coach S4, nobody cleaned it.", "Cleaning"),
    ("The compartment floor is extremely dirty and unhygienic.", "Cleaning"),
    ("Dustbin is overflowing and no housekeeping seen since morning.", "Cleaning"),
    ("The seat covers are stained and smelly.", "Cleaning"),
    ("Coach is very unclean with food waste lying around.", "Cleaning"),
    ("The toilet is blocked and not flushing properly.", "Cleaning"),
    ("No cleaning staff visible and coach is filthy.", "Cleaning"),
    ("Dirty bedrolls provided, they appear unwashed.", "Cleaning"),
    ("Garbage scattered throughout the compartment.", "Cleaning"),
    ("Washroom is out of order and very smelly.", "Cleaning"),
    ("No soap or hand wash in the toilet.", "Cleaning"),
    ("The coach is not swept since departure.", "Cleaning"),
    ("Food waste and litter everywhere in the coach.", "Cleaning"),
    ("Toilet doors are broken and unhygienic condition.", "Cleaning"),
    ("Floor is wet and slippery due to poor drainage.", "Cleaning"),
    ("No one came to clean the compartment for hours.", "Cleaning"),
    ("The blankets provided are dirty and stained.", "Cleaning"),
    ("Coach S7 is extremely dirty and needs immediate cleaning.", "Cleaning"),

    # Electrical
    ("The fan in my compartment is not working.", "Electrical"),
    ("AC is not cooling at all, temperature is very high.", "Electrical"),
    ("Charging point in berth 32 is not functional.", "Electrical"),
    ("All lights in the coach are off since last 2 hours.", "Electrical"),
    ("The socket near seat 14 gives electric shock.", "Electrical"),
    ("Air conditioning stopped working mid journey.", "Electrical"),
    ("The reading light above berth 5 is broken.", "Electrical"),
    ("There is no power supply in the entire coach.", "Electrical"),
    ("Fan is making loud noise and vibrating badly.", "Electrical"),
    ("Mobile charging port is damaged and sparking.", "Electrical"),
    ("AC is blowing hot air instead of cold.", "Electrical"),
    ("Emergency light is not working in the coach.", "Electrical"),
    ("Overhead fan fell from its mount, dangerous situation.", "Electrical"),
    ("Coach lights flickering constantly since departure.", "Electrical"),
    ("No electricity in lower berth charging points.", "Electrical"),
    ("The AC remote control is missing from our coach.", "Electrical"),
    ("Heater in coach not working during cold night.", "Electrical"),
    ("Power outage in entire compartment for 3 hours.", "Electrical"),
    ("Plug point near window seat is broken and unsafe.", "Electrical"),
    ("Fan speed not adjustable, stuck at high speed.", "Electrical"),

    # Security
    ("There was a theft attempt in my coach, someone stole my bag.", "Security"),
    ("A suspicious person is behaving strangely in coach B2.", "Security"),
    ("Chain snatching incident occurred on the train.", "Security"),
    ("Passengers are drinking alcohol and creating trouble.", "Security"),
    ("Someone is threatening other passengers in the compartment.", "Security"),
    ("I witnessed a robbery attempt in the pantry car.", "Security"),
    ("Eve teasing complaint against co-passenger in ladies coach.", "Security"),
    ("A group of men are gambling openly in the compartment.", "Security"),
    ("Unidentified bag left unattended near the door area.", "Security"),
    ("Intoxicated passenger causing disturbance to other travelers.", "Security"),
    ("Fight broke out between passengers, need immediate help.", "Security"),
    ("Passenger being harassed by ticket checker for bribe.", "Security"),
    ("Woman passenger feels unsafe due to male intrusion.", "Security"),
    ("Unauthorized persons without ticket creating trouble.", "Security"),
    ("Assault complaint: co-passenger hit me without reason.", "Security"),
    ("Suspicious package found under the seat in coach C4.", "Security"),
    ("A passenger collapsed and may need medical assistance.", "Security"),
    ("Fire spotted near pantry car, immediate attention required.", "Security"),
    ("Medical emergency, passenger having heart attack.", "Security"),
    ("Unauthorized vendor selling food without license harassing passengers.", "Security"),

    # Staff Behavior
    ("The TTE was very rude and used abusive language.", "Staff Behavior"),
    ("Railway staff refused to help when I asked for assistance.", "Staff Behavior"),
    ("The catering staff was extremely unprofessional and rude.", "Staff Behavior"),
    ("TTE demanded bribe for seat allocation.", "Staff Behavior"),
    ("Staff ignored my complaint and walked away.", "Staff Behavior"),
    ("The pantry staff provided stale food and argued when I complained.", "Staff Behavior"),
    ("Train conductor was misbehaving with elderly passengers.", "Staff Behavior"),
    ("Staff member was sleeping on duty and not responding.", "Staff Behavior"),
    ("Railway employee was using mobile phone while on duty.", "Staff Behavior"),
    ("TTE allotted my reserved seat to someone else.", "Staff Behavior"),
    ("Staff member was drunk on duty, causing concern.", "Staff Behavior"),
    ("No response from any staff member for the past 2 hours.", "Staff Behavior"),
    ("The TTE asked for money to confirm my waiting ticket.", "Staff Behavior"),
    ("Pantry staff gave wrong order and refused to replace it.", "Staff Behavior"),
    ("Staff abused verbally when I raised a legitimate complaint.", "Staff Behavior"),
    ("Conductor did not provide the requested blanket despite repeated requests.", "Staff Behavior"),
    ("TTE was very cooperative, this is a positive feedback.", "Staff Behavior"),
    ("Staff mishandled luggage and damaged my belongings.", "Staff Behavior"),
    ("No staff available for emergency bell response for 30 mins.", "Staff Behavior"),
    ("Ticket checker gave incorrect information about train schedule.", "Staff Behavior"),

    # Amenities
    ("There is no water in the pantry car, passengers are thirsty.", "Amenities"),
    ("Food quality is very poor and overpriced.", "Amenities"),
    ("Bedroll not provided despite booking 3AC coach.", "Amenities"),
    ("The seat is broken and cannot be reclined.", "Amenities"),
    ("Window in my berth is broken and cannot be closed.", "Amenities"),
    ("No drinking water available in the coach.", "Amenities"),
    ("Pantry car is serving stale and cold food.", "Amenities"),
    ("The door of the coach is stuck and cannot be closed.", "Amenities"),
    ("Pillow covers not provided in sleeper class.", "Amenities"),
    ("Food served was cold, stale and made me sick.", "Amenities"),
    ("Wi-Fi not working despite being advertised for this train.", "Amenities"),
    ("The luggage rack is broken and cannot hold bags.", "Amenities"),
    ("No mineral water available at pantry even after paying.", "Amenities"),
    ("Seat number mentioned on ticket does not match physical seat.", "Amenities"),
    ("Bio-toilet door latch is broken, privacy issue.", "Amenities"),
    ("Drinking water dispenser is not functional.", "Amenities"),
    ("Food ordered on app not delivered after 2 hours.", "Amenities"),
    ("The berth ladder is broken and dangerous to climb.", "Amenities"),
    ("No newspaper provided despite subscription in premium coach.", "Amenities"),
    ("Pantry car closed before the scheduled closing time.", "Amenities"),
]

# ── Build DataFrame ───────────────────────────────────────────────────────────
df = pd.DataFrame(DATA, columns=["text", "category"])

# Save CSV
os.makedirs("data", exist_ok=True)
df.to_csv("data/complaints.csv", index=False)
print(f"Dataset saved: {len(df)} samples across {df['category'].nunique()} categories")

# ── Train / Test Split ────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["category"], test_size=0.2, random_state=42, stratify=df["category"]
)

# ── Pipeline: TF-IDF + Naive Bayes ───────────────────────────────────────────
model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=5000)),
    ("clf", MultinomialNB(alpha=0.5)),
])

model.fit(X_train, y_train)
y_pred = model.predict(X_test)

acc = accuracy_score(y_test, y_pred)
print(f"\nValidation Accuracy: {acc:.2%}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# ── Save Model ────────────────────────────────────────────────────────────────
os.makedirs("backend/models", exist_ok=True)
joblib.dump(model, "backend/models/nlp_model.pkl")
print("\n✅ Model saved to backend/models/nlp_model.pkl")
