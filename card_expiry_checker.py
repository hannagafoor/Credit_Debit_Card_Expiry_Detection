"""
Card Expiry Checker (OCR)
-------------------------
Reads the expiry date (MM/YY) from a credit/debit card image and checks
whether the card is expired.

Usage:
    python card_expiry_checker.py --image card.jpg
    python card_expiry_checker.py --webcam        (press SPACE to capture, Q to quit)
"""

import argparse
import re
import sys
from datetime import date

import cv2
import easyocr

# MM/YY or MM/YYYY, separators: / - space
DATE_PATTERN = re.compile(r"(0[1-9]|1[0-2])\s*[/\-\s]\s*(\d{4}|\d{2})(?!\d)")

# Common OCR mix-ups when a character should be a digit
DIGIT_FIXES = str.maketrans({"O": "0", "o": "0", "I": "1", "l": "1", "|": "1",
                             "S": "5", "B": "8", "Z": "2"})

_reader = None


def get_reader():
    """Load the OCR model once (first run downloads the model)."""
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["en"], gpu=False)
    return _reader


def preprocess(img):
    """Return several image variants to improve OCR on embossed/shiny cards."""
    h, w = img.shape[:2]
    scale = 1200 / max(h, w)
    img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    blur = cv2.GaussianBlur(clahe, (3, 3), 0)
    thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 31, 10)
    return [img, clahe, thresh, cv2.bitwise_not(thresh)]


def find_dates(text_list):
    """Find all MM/YY candidates in OCR text. Returns list of (month, year)."""
    found = []
    for text in text_list:
        cleaned = text.translate(DIGIT_FIXES)
        for m in DATE_PATTERN.finditer(cleaned):
            month, year = int(m.group(1)), m.group(2)
            year = int(year) + 2000 if len(year) == 2 else int(year)
            found.append((month, year))
    return found


def extract_expiry(img):
    """Run OCR on all variants and return the most likely expiry (month, year)."""
    reader = get_reader()
    candidates = []
    for variant in preprocess(img):
        texts = reader.readtext(variant, detail=0, paragraph=False)
        candidates += find_dates(texts)
        candidates += find_dates([" ".join(texts)])  # catches dates split across boxes

    if not candidates:
        return None

    # Drop implausible reads (OCR noise), e.g. year 2089
    this_year = date.today().year
    plausible = [c for c in set(candidates) if this_year - 10 <= c[1] <= this_year + 12]
    if not plausible:
        return None

    # Cards may also show a "valid from" date; the expiry is the latest one.
    return max(plausible, key=lambda c: (c[1], c[0]))


def is_expired(month, year, today=None):
    """A card is valid through the LAST day of its expiry month."""
    today = today or date.today()
    return (year, month) < (today.year, today.month)


def check_image(img):
    result = extract_expiry(img)
    if result is None:
        print("Could not detect an expiry date. Try a sharper, well-lit, flat photo.")
        return None
    month, year = result
    status = "EXPIRED" if is_expired(month, year) else "VALID"
    print(f"Detected expiry: {month:02d}/{year % 100:02d}  ->  {status}")
    return status


def run_webcam():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        sys.exit("Cannot open webcam.")
    print("SPACE = capture, Q = quit")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        cv2.imshow("Card scanner", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(" "):
            check_image(frame)
        elif key == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Check if a card is expired via OCR.")
    parser.add_argument("--image", help="Path to card image")
    parser.add_argument("--webcam", action="store_true", help="Use webcam capture")
    args = parser.parse_args()

    if args.webcam:
        run_webcam()
    elif args.image:
        img = cv2.imread(args.image)
        if img is None:
            sys.exit(f"Could not read image: {args.image}")
        check_image(img)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
