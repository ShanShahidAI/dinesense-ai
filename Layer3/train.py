import json
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, ConfusionMatrixDisplay
from config import DATA, ASPECTS, SENTIMENTS, SEED
from preprocessing import load_sentences, aspect_rows, split_data, condition

def candidates():
    return {'Logistic Regression': LogisticRegression(max_iter=1500, C=3, class_weight='balanced', random_state=SEED),
            'Multinomial Naive Bayes': MultinomialNB(alpha=.3),
            'Linear SVM': LinearSVC(C=.7, class_weight='balanced', random_state=SEED)}

def pipeline(est):
    return Pipeline([('tfidf', TfidfVectorizer(ngram_range=(1,2), min_df=1, sublinear_tf=True)), ('classifier', est)])

def scores(y,p,labels):
    return {'accuracy': float(accuracy_score(y,p)), 'precision_macro': float(precision_score(y,p,labels=labels,average='macro',zero_division=0)), 'recall_macro': float(recall_score(y,p,labels=labels,average='macro',zero_division=0)), 'f1_macro': float(f1_score(y,p,labels=labels,average='macro',zero_division=0))}

def conditioned(df):
    return [condition(r.review,r.aspect) for r in df.itertuples()]

def make_figures(rows, metrics):
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    for column, name, color in [('sentiment','sentiment_distribution','#0f766e'),('aspect','aspect_distribution','#2563eb')]:
        fig,ax=plt.subplots(figsize=(8,4.1)); rows[column].value_counts().plot.barh(ax=ax,color=color); ax.set_xlabel('Labeled aspect entries'); ax.set_title(column.title()+' distribution'); fig.tight_layout(); fig.savefig(DATA/'figures'/f'{name}.png',dpi=140);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.1)); names=list(metrics['sentiment']['validation']); vals=[metrics['sentiment']['validation'][n]['f1_macro'] for n in names]; ax.barh(names,vals,color='#0f766e');ax.set_xlim(0,1);ax.set_title('Sentiment model comparison | validation macro F1');ax.bar_label(ax.containers[0],fmt='%.3f',padding=3);fig.tight_layout();fig.savefig(DATA/'figures'/'model_comparison.png',dpi=140);plt.close(fig)
    fig,ax=plt.subplots(figsize=(6.5,5));ConfusionMatrixDisplay(np.array(metrics['sentiment']['test_confusion']),display_labels=SENTIMENTS).plot(ax=ax,cmap='Blues',colorbar=False);ax.set_title('Sentiment | internal held-out test');fig.tight_layout();fig.savefig(DATA/'figures'/'confusion_matrix.png',dpi=140);plt.close(fig)

def run_training():
    df=load_sentences('Restaurants_Train_v2.xml'); rows=aspect_rows(df); rows.to_csv(DATA/'dataset'/'restaurant_aspects.csv',index=False)
    train,val,test=split_data(df); a,b,c=map(aspect_rows,(train,val,test)); trainval=pd.concat([train,val]); ab=aspect_rows(trainval)
    metrics={'dataset':{'sentences':len(df),'labeled_aspects':len(rows),'official_unlabeled_sentences':800,'aspect_counts':rows.aspect.value_counts().to_dict(),'sentiment_counts':rows.sentiment.value_counts().to_dict(),'split_sentences':dict(zip(['train','validation','test'],map(len,[train,val,test]))),'split_aspects':dict(zip(['train','validation','test'],map(len,[a,b,c]))),'source':'SemEval 2014 Task 4, uploaded Kaggle archive; official test sentiment labels absent'},'sentiment':{'validation':{}},'aspect':{'validation':{}}}
    for name,est in candidates().items():
        model=pipeline(est);model.fit(conditioned(a),a.sentiment);metrics['sentiment']['validation'][name]=scores(b.sentiment,model.predict(conditioned(b)),SENTIMENTS)
    best=max(metrics['sentiment']['validation'],key=lambda n:metrics['sentiment']['validation'][n]['f1_macro']);model=pipeline(candidates()[best]);model.fit(conditioned(ab),ab.sentiment);pred=model.predict(conditioned(c));metrics['sentiment'].update(best_model=best,test=scores(c.sentiment,pred,SENTIMENTS),test_confusion=confusion_matrix(c.sentiment,pred,labels=SENTIMENTS).tolist());joblib.dump(model,DATA/'models'/'sentiment_model.joblib');c.assign(predicted_sentiment=pred).to_csv(DATA/'predictions'/'sentiment_test.csv',index=False)
    mlb=MultiLabelBinarizer(classes=ASPECTS);mlb.fit([ASPECTS]);encode=lambda frame:mlb.transform([[x[0] for x in cats] for cats in frame.categories])
    for name,est in candidates().items():
        m=pipeline(OneVsRestClassifier(est));m.fit(train.review,encode(train));pr=m.predict(val.review);metrics['aspect']['validation'][name]={'f1_macro':float(f1_score(encode(val),pr,average='macro',zero_division=0)),'f1_micro':float(f1_score(encode(val),pr,average='micro',zero_division=0)),'exact_match':float(accuracy_score(encode(val),pr))}
    best_a=max(metrics['aspect']['validation'],key=lambda n:metrics['aspect']['validation'][n]['f1_macro']);am=pipeline(OneVsRestClassifier(candidates()[best_a]));am.fit(trainval.review,encode(trainval));ap=am.predict(test.review);metrics['aspect'].update(best_model=best_a,test={'f1_macro':float(f1_score(encode(test),ap,average='macro',zero_division=0)),'f1_micro':float(f1_score(encode(test),ap,average='micro',zero_division=0)),'exact_match':float(accuracy_score(encode(test),ap))});joblib.dump(am,DATA/'models'/'aspect_model.joblib')
    pd.DataFrame({'sentence_id':test.sentence_id,'review':test.review,'actual_aspects':[' | '.join(x) for x in mlb.inverse_transform(encode(test))],'predicted_aspects':[' | '.join(x) for x in mlb.inverse_transform(ap)]}).to_csv(DATA/'predictions'/'aspect_test.csv',index=False)
    official=aspect_rows(load_sentences('Restaurants_Test_Data_phaseB.xml'));official.assign(predicted_sentiment=model.predict(conditioned(official))).to_csv(DATA/'predictions'/'official_unlabeled_predictions.csv',index=False)
    for label,frame in [('train',train),('validation',val),('test',test)]:frame.assign(split=label).drop(columns='categories').to_csv(DATA/'results'/f'{label}_sentences.csv',index=False)
    (DATA/'results'/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8');make_figures(rows,metrics);return metrics

if __name__=='__main__':
    print(json.dumps(run_training(),indent=2))
