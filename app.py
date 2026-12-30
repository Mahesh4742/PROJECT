from flask import Flask, render_template, request
from pathlib import Path
import numpy as np
import random
import json
import pickle
import nltk
from nltk.stem import WordNetLemmatizer
try:
    from keras.models import load_model
except ImportError:
    load_model = None

BASE_DIR = Path(__file__).resolve().parent
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

# Download required NLTK data (safe to run on startup, caches locally)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab') # specifically for newer NLTK versions

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

model = None
intents = {"intents": []}
words = []
classes = []
lemmatizer = WordNetLemmatizer()

try:
    with (BASE_DIR / "intents.json").open("r", encoding="utf-8") as intents_file:
        intents = json.load(intents_file)
except (FileNotFoundError, json.JSONDecodeError) as error:
    print(f"Could not load intents.json: {error}")

try:
    with (BASE_DIR / "words.pkl").open("rb") as words_file:
        words = pickle.load(words_file)
    with (BASE_DIR / "classes.pkl").open("rb") as classes_file:
        classes = pickle.load(classes_file)
except (FileNotFoundError, pickle.UnpicklingError, EOFError) as error:
    print(f"Could not load chatbot vocabulary: {error}")

try:
    if load_model is not None:
        model = load_model(BASE_DIR / "chatbot_model.h5", compile=False)
    else:
        print("TensorFlow/Keras is unavailable; chatbot fallback responses will be used.")
except (OSError, ValueError, ImportError) as error:
    print(f"Could not load chatbot_model.h5: {error}")

def clean_up_sentence(sentence):
    sentence_words = nltk.word_tokenize(sentence)
    sentence_words = [lemmatizer.lemmatize(word.lower()) for word in sentence_words]
    return sentence_words

def bow(sentence, words, show_details=True):
    sentence_words = clean_up_sentence(sentence)
    bag = [0]*len(words) 
    for s in sentence_words:
        for i,w in enumerate(words):
            if w == s: 
                bag[i] = 1
                if show_details:
                    print ("found in bag: %s" % w)
    return(np.array(bag))

def predict_class(sentence, model):    
    if not sentence:
        return []
    if model is None:
        sentence_words = set(clean_up_sentence(sentence))
        best_match = None
        best_score = 0
        for intent in intents.get("intents", []):
            for pattern in intent.get("patterns", []):
                pattern_words = set(clean_up_sentence(pattern))
                if not pattern_words:
                    continue
                overlap = len(sentence_words & pattern_words)
                score = overlap / len(pattern_words)
                if overlap and score > best_score:
                    best_score = score
                    best_match = intent["tag"]
        if best_match:
            return [{"intent": best_match, "probability": str(best_score)}]
        return []
    p = bow(sentence, words,show_details=False)
    res = model.predict(np.array([p]))[0]
    ERROR_THRESHOLD = 0.25
    results = [[i,r] for i,r in enumerate(res) if r>ERROR_THRESHOLD]
    results.sort(key=lambda x: x[1], reverse=True)
    return_list = []
    for r in results:
        return_list.append({"intent": classes[r[0]], "probability": str(r[1])})
    return return_list

def get_response(ints, intents_json):
    if not ints:
        return "I'm sorry, I didn't quite understand that."
    tag = ints[0]['intent']
    list_of_intents = intents_json['intents']
    for i in list_of_intents:
        if(i['tag'] == tag):
            result = random.choice(i['responses'])
            break
    return result

@app.route("/")
def home():
    return render_template("MainPG.html")

@app.route("/about.html")
def about():
    return render_template("about.html")

@app.route("/MainPG.html")
def main():
    return render_template("MainPG.html")

@app.route("/courses.html")
def courses_page():
    return render_template("courses.html")


@app.route("/admissions.html")
def admissions():
    return render_template("admissions.html")

@app.route("/contact.html")
def contact():
    return render_template("contact.html")

@app.route("/MAIN GAL.html")
def gallery():
    return render_template("MAIN GAL.html")

@app.route("/Home.html")
def home_page():
    return render_template("Home.html")

@app.route("/galslides.html")
def palslides():
    return render_template("galslides.html")

@app.route("/CSGAL1.html")
def csgal1():
    return render_template("CSGAL1.html")

@app.route("/index.html")
def gallery_index():
    return render_template("MAIN GAL.html")

@app.route("/me.html")
def mechanical_gallery():
    return render_template("CSGAL1.html")

@app.route("/ce.html")
def civil_gallery():
    return render_template("CSGAL1.html")

@app.route("/ec.html")
def electrical_gallery():
    return render_template("CSGAL1.html")

@app.route("/cs.html")
def computer_gallery():
    return render_template("galslides.html")


@app.route("/get")
def chatbot_response():
    user_text = request.args.get("msg", "").strip()
    if not user_text:
        return "Please enter a message.", 400
    ints = predict_class(user_text, model)
    res = get_response(ints, intents)
    return res


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
