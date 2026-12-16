import re
import xml.etree.ElementTree as ET
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from config import DATA, SEED

def load_sentences(filename):
    rows = []
    for s in ET.parse(DATA / 'dataset' / filename).getroot().findall('sentence'):
        text = ' '.join((s.findtext('text') or '').split())
        if text:
            rows.append({'sentence_id': s.get('id'), 'review': text,
                         'categories': [(a.get('category'), a.get('polarity')) for a in s.findall('./aspectCategories/aspectCategory')]})
    return pd.DataFrame(rows)

def aspect_rows(sentences):
    return pd.DataFrame([{'sentence_id': row.sentence_id, 'review': row.review, 'aspect': a, 'sentiment': y}
                         for row in sentences.itertuples() for a,y in row.categories], columns=['sentence_id','review','aspect','sentiment'])

def normalize(text):
    return re.sub(r'\W+', ' ', text.lower()).strip()

def split_data(df):
    groups = df.review.map(normalize)
    tr, rest = next(GroupShuffleSplit(n_splits=1, test_size=.30, random_state=SEED).split(df, groups=groups))
    train, hold = df.iloc[tr], df.iloc[rest]
    va, te = next(GroupShuffleSplit(n_splits=1, test_size=.50, random_state=SEED).split(hold, groups=hold.review.map(normalize)))
    return train, hold.iloc[va], hold.iloc[te]

def condition(review, aspect):
    tag = aspect.replace('/', '_')
    words = re.findall(r"\b[\w']+\b", review.lower())
    return review + ' aspect_' + tag + ' ' + ' '.join(tag + '__' + w for w in words)
