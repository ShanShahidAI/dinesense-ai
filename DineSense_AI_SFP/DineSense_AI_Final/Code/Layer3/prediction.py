import re
from functools import lru_cache
import joblib
from config import DATA, ASPECTS, SENTIMENTS
from preprocessing import condition
from inference import recommend

@lru_cache(maxsize=1)
def models():
    return (joblib.load(DATA/'models'/'aspect_model.joblib'),joblib.load(DATA/'models'/'sentiment_model.joblib'))

def analyze(review):
    if not isinstance(review,str) or not review.strip():raise ValueError('Enter an English review.')
    if len(review)>3000:raise ValueError('Maximum 3000 characters.')
    aspect_model,sentiment_model=models()
    segments=[s.strip(' ,.!') for s in re.split(r'[.!?;]+|\b(?:but|however|although|whereas)\b',review,flags=re.I) if s.strip(' ,.!')]
    results=[]
    for segment in segments:
        labels=aspect_model.predict([segment])[0]
        for name,present in zip(ASPECTS,labels):
            if present:
                x=condition(segment,name); sentiment=str(sentiment_model.predict([x])[0]);results.append({'aspect':name,'sentiment':sentiment,'text':segment})
    counts={s:sum(a['sentiment']==s for a in results) for s in SENTIMENTS}
    overall='Uncertain' if not results else ('Mixed' if counts['conflict'] or (counts['positive'] and counts['negative']) else max(counts,key=counts.get).title())
    return {'overall':overall,'aspects':results,'counts':counts,'suggestions':recommend(results),'disclaimer':'ML predictions, not verified facts. Clause splitting and recommendation rules are heuristic. No calibrated confidence is claimed.'}
