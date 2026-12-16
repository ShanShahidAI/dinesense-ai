from collections import Counter
from database import history

def summary():
    records=history(); counts=Counter();aspects=Counter();overall=Counter()
    for r in records:
        overall.update([r['result']['overall']]);counts.update(r['result']['counts']);aspects.update(a['aspect'] for a in r['result']['aspects'])
    return {'reviews':len(records),'sentiments':dict(counts),'aspects':dict(aspects),'overall':dict(overall)}
