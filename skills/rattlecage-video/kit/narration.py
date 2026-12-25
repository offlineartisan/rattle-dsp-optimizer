"""What the narrator says: (key, words, seconds of quiet after). SCREEN gives spellings for the subtitles."""

LINES = [
    ("hook", "This is the starter film. Replace these lines with your own.", 0.8),
    ("body", "Every picture waits for a word. This box appears when the narrator says box.", 0.9),
    ("recap", "Change the words, and the pictures move with them.", 4.2),
]  # fmt: skip

SCREEN = {}  # "Tomo Pie": "TomoPy", "a hundred and four": "104"

# The lines that open a new scene, after the first. The last one is the recap.
CUTS = ("body", "recap")
