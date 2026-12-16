"""Evaluate the complete live analyzer, not just sentiment with gold categories."""
import json
from config import DATA
from preprocessing import load_sentences,split_data
from prediction import analyze

def evaluate():
    _,_,test=split_data(load_sentences('Restaurants_Train_v2.xml'))
    tp=fp=fn=exact=0
    for r in test.itertuples():
        gold=set(map(tuple,r.categories))
        pred={(a['aspect'],a['sentiment']) for a in analyze(r.review)['aspects']}
        tp+=len(gold&pred);fp+=len(pred-gold);fn+=len(gold-pred);exact+=gold==pred
    result={'test_sentences':len(test),'micro_precision':tp/(tp+fp),'micro_recall':tp/(tp+fn),'micro_f1':2*tp/(2*tp+fp+fn),'exact_match':exact/len(test)}
    (DATA/'results'/'end_to_end.json').write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
