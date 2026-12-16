from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Layer2'
FRONTEND = ROOT / 'Layer1'
ASPECTS = ['food', 'service', 'price', 'ambience', 'anecdotes/miscellaneous']
SENTIMENTS = ['positive', 'negative', 'neutral', 'conflict']
SEED = 42
