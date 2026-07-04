import json
import nltk
from collections import Counter
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
import re

# Ensure nltk downloaded
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('taggers/averaged_perceptron_tagger')
    nltk.data.find('taggers/averaged_perceptron_tagger_eng')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('averaged_perceptron_tagger')
    nltk.download('averaged_perceptron_tagger_eng')

def get_noun_chunks(text):
    sentences = sent_tokenize(text)
    stop_words = set(stopwords.words('english'))
    noun_phrases = []
    
    grammar = "NP: {<JJ>*<NN|NNS|NNP|NNPS>+}"
    cp = nltk.RegexpParser(grammar)
    
    for sentence in sentences:
        words = word_tokenize(sentence)
        words = [w for w in words if w.lower() not in stop_words and len(w) > 2]
        tagged = nltk.pos_tag(words)
        tree = cp.parse(tagged)
        
        for subtree in tree.subtrees():
            if type(subtree) == nltk.tree.Tree and subtree.label() == 'NP':
                np = " ".join([word for word, tag in subtree.leaves()])
                # simple cleanup
                np = re.sub(r'[^a-zA-Z0-9\s]', '', np).strip()
                if len(np.split()) <= 3 and len(np) > 2:
                    noun_phrases.append(np.lower())
                
    return noun_phrases

def generate_mindmap_json(text: str) -> str:
    noun_phrases = get_noun_chunks(text)
    
    if not noun_phrases:
        return json.dumps({"name": "No Content", "children": []})
        
    counts = Counter(noun_phrases)
    most_common = counts.most_common(15)
    
    if not most_common:
         return json.dumps({"name": "Main Topic", "children": []})
         
    root_concept = most_common[0][0].title()
    branch_count = min(4, len(most_common) - 1)
    
    children = []
    
    for i in range(1, 1 + branch_count):
        branch = most_common[i][0].title()
        
        subtopics = []
        for j in range(1 + branch_count + (i-1)*2, min(1 + branch_count + i*2, len(most_common))):
            subtopics.append({"name": most_common[j][0].title()})
            
        children.append({
            "name": branch,
            "children": subtopics
        })
        
    mindmap = {
        "name": root_concept,
        "children": children
    }
    
    return json.dumps(mindmap)
