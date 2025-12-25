import os
import json
from flask import Flask, render_template, send_from_directory, abort

app = Flask(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTICLES_PATH = os.path.join(BASE_DIR, 'summaries', 'latest_articles.json')
ANKI_DECKS_DIR = os.path.join(BASE_DIR, 'anki_decks')

@app.route('/')
def home():
    # Load articles
    articles = []
    if os.path.exists(ARTICLES_PATH):
        with open(ARTICLES_PATH, 'r', encoding='utf-8') as f:
            articles = json.load(f)
    # List Anki decks
    anki_files = []
    if os.path.exists(ANKI_DECKS_DIR):
        anki_files = [f for f in os.listdir(ANKI_DECKS_DIR) if f.endswith('.apkg')]
        anki_files.sort(reverse=True)
    return render_template('home.html', articles=articles, anki_files=anki_files)

@app.route('/anki_decks/<filename>')
def download_deck(filename):
    if os.path.exists(os.path.join(ANKI_DECKS_DIR, filename)):
        return send_from_directory(ANKI_DECKS_DIR, filename, as_attachment=True)
    abort(404)

if __name__ == '__main__':
    app.run(debug=True, port=5002)
