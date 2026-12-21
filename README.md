# Credit/Debit Card Expiry Detection

AI-based OCR system that reads the expiry date (MM/YY) from a card image and checks whether the card is valid or expired.

## How it works
1. Preprocess image (OpenCV)
2. Extract text (EasyOCR)
3. Find MM/YY with regex
4. Compare with current date, then output VALID or EXPIRED

## Setup
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Usage
```
python card_expiry_checker.py --image samples/card1.jpg
python card_expiry_checker.py --webcam
streamlit run app.py
```

## Privacy
Only the expiry date is extracted. Card numbers and CVV are never read or stored. Use sample cards with sensitive digits covered.
