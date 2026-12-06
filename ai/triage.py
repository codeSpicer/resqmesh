"""Standalone transparent baseline triage used for offline classification."""
from backend.app.classifier import classify
if __name__ == '__main__':
    while True:
        text=input('Emergency description (q to quit): ')
        if text.lower()=='q': break
        print(classify(text))
