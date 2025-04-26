import os
import json
from flask import Flask, render_template, send_from_directory, abort

app = Flask(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUMMARIES_PATH = os.path.join(BASE_DIR, 'emergency_med_scraper', 'summaries', 'latest_summaries.json')
ANKI_DECKS_DIR = os.path.join(BASE_DIR, 'anki_decks')

@app.route('/')
def home():
    # Load summaries
    summaries = {}
    if os.path.exists(SUMMARIES_PATH):
        with open(SUMMARIES_PATH, 'r', encoding='utf-8') as f:
            summaries = json.load(f)
    # List Anki decks
    anki_files = []
    if os.path.exists(ANKI_DECKS_DIR):
        anki_files = [f for f in os.listdir(ANKI_DECKS_DIR) if f.endswith('.apkg')]
        anki_files.sort(reverse=True)
    return render_template('home.html', summaries=summaries, anki_files=anki_files)

@app.route('/summary/<path:url>')
def summary_detail(url):
    if os.path.exists(SUMMARIES_PATH):
        with open(SUMMARIES_PATH, 'r', encoding='utf-8') as f:
            summaries = json.load(f)
        summary = summaries.get(url)
        if summary:
            return render_template('summary.html', url=url, summary=summary)
    abort(404)

@app.route('/anki/<filename>')
def download_anki(filename):
    if os.path.exists(os.path.join(ANKI_DECKS_DIR, filename)):
        return send_from_directory(ANKI_DECKS_DIR, filename, as_attachment=True)
    abort(404)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
