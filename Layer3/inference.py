"""Transparent expert rules, not learned recommendations."""
ADVICE={'food':'Review ingredient quality, preparation and consistency.','service':'Review waiting times, staff responsiveness and customer care.','price':'Review menu pricing and value for money.','ambience':'Review cleanliness, seating, noise and lighting.','anecdotes/miscellaneous':'Investigate the specific issue and request more detailed feedback.'}

def recommend(aspects):
    issues = [a['aspect'] for a in aspects if a['sentiment'] in ('negative','conflict')]
    return list(dict.fromkeys(ADVICE[a] for a in issues)) or ['Continue monitoring feedback; no specific negative aspect was detected.']
