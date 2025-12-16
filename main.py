from flask import Flask, render_template, request, jsonify
from collections import Counter
import re
from textblob import TextBlob
from langdetect import detect, detect_langs
import json
from datetime import datetime

app = Flask(__name__)

class TextAnalyzer:
    def __init__(self, text):
        self.original_text = text
        self.cleaned_text = self._clean_text(text)
        
    def _clean_text(self, text):
        return re.sub(r'\s+', ' ', text).strip()
    
    def _get_words(self):
        words = re.findall(r'\b[a-zA-ZÀ-ÿ]+\b', self.cleaned_text.lower())
        return words
    
    def _get_sentences(self):
        sentences = re.split(r'[.!?]+', self.cleaned_text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _get_paragraphs(self):
        paragraphs = self.original_text.split('\n\n')
        return [p.strip() for p in paragraphs if p.strip()]
    
    def count_characters(self):
        return {
            'with_spaces': len(self.cleaned_text),
            'without_spaces': len(self.cleaned_text.replace(' ', ''))
        }
    
    def count_words(self):
        return len(self._get_words())
    
    def count_sentences(self):
        return len(self._get_sentences())
    
    def count_paragraphs(self):
        return len(self._get_paragraphs())
    
    def get_most_frequent_words(self, n=10):
        words = self._get_words()
        counter = Counter(words)
        return counter.most_common(n)
    
    def get_longest_words(self, n=5):
        words = list(set(self._get_words()))
        sorted_words = sorted(words, key=len, reverse=True)
        return [(w, len(w)) for w in sorted_words[:n]]
    
    def get_shortest_words(self, n=5):
        words = list(set(self._get_words()))
        sorted_words = sorted(words, key=len)
        return [(w, len(w)) for w in sorted_words[:n]]
    
    def get_average_word_length(self):
        words = self._get_words()
        if not words:
            return 0
        return round(sum(len(w) for w in words) / len(words), 2)
    
    def get_average_sentence_length(self):
        sentences = self._get_sentences()
        if not sentences:
            return 0
        word_counts = [len(re.findall(r'\b[a-zA-ZÀ-ÿ]+\b', s)) for s in sentences]
        return round(sum(word_counts) / len(word_counts), 2)
    
    def analyze_sentiment(self):
        try:
            blob = TextBlob(self.cleaned_text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            if polarity > 0.1:
                sentiment_label = "Positif"
                sentiment_emoji = "😊"
            elif polarity < -0.1:
                sentiment_label = "Négatif"
                sentiment_emoji = "😞"
            else:
                sentiment_label = "Neutre"
                sentiment_emoji = "😐"
            
            if subjectivity > 0.5:
                subjectivity_label = "Subjectif"
            else:
                subjectivity_label = "Objectif"
            
            return {
                'polarity': round(polarity, 3),
                'subjectivity': round(subjectivity, 3),
                'sentiment_label': sentiment_label,
                'sentiment_emoji': sentiment_emoji,
                'subjectivity_label': subjectivity_label
            }
        except:
            return {
                'polarity': 0,
                'subjectivity': 0,
                'sentiment_label': "Inconnu",
                'sentiment_emoji': "❓",
                'subjectivity_label': "Inconnu"
            }
    
    def detect_language(self):
        try:
            main_lang = detect(self.cleaned_text)
            all_langs = detect_langs(self.cleaned_text)
            
            lang_names = {
                'fr': 'Français',
                'en': 'Anglais',
                'es': 'Espagnol',
                'de': 'Allemand',
                'it': 'Italien',
                'pt': 'Portugais',
                'nl': 'Néerlandais',
                'ru': 'Russe',
                'zh-cn': 'Chinois',
                'ja': 'Japonais',
                'ko': 'Coréen',
                'ar': 'Arabe'
            }
            
            detected_langs = []
            for lang in all_langs[:3]:
                lang_code = str(lang).split(':')[0]
                prob = float(str(lang).split(':')[1])
                lang_name = lang_names.get(lang_code, lang_code.upper())
                detected_langs.append({
                    'code': lang_code,
                    'name': lang_name,
                    'probability': round(prob * 100, 1)
                })
            
            return {
                'main_language': lang_names.get(main_lang, main_lang.upper()),
                'main_code': main_lang,
                'all_detected': detected_langs
            }
        except:
            return {
                'main_language': 'Inconnu',
                'main_code': 'unknown',
                'all_detected': []
            }
    
    def get_word_length_distribution(self):
        words = self._get_words()
        distribution = Counter(len(w) for w in words)
        return dict(sorted(distribution.items()))
    
    def get_full_analysis(self):
        chars = self.count_characters()
        sentiment = self.analyze_sentiment()
        language = self.detect_language()
        
        return {
            'statistics': {
                'characters_with_spaces': chars['with_spaces'],
                'characters_without_spaces': chars['without_spaces'],
                'words': self.count_words(),
                'sentences': self.count_sentences(),
                'paragraphs': self.count_paragraphs(),
                'average_word_length': self.get_average_word_length(),
                'average_sentence_length': self.get_average_sentence_length()
            },
            'most_frequent_words': self.get_most_frequent_words(10),
            'longest_words': self.get_longest_words(5),
            'shortest_words': self.get_shortest_words(5),
            'word_length_distribution': self.get_word_length_distribution(),
            'sentiment': sentiment,
            'language': language,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    text = data.get('text', '')
    
    if not text.strip():
        return jsonify({'error': 'Veuillez entrer du texte à analyser'}), 400
    
    analyzer = TextAnalyzer(text)
    results = analyzer.get_full_analysis()
    
    return jsonify(results)


@app.route('/export', methods=['POST'])
def export_report():
    data = request.get_json()
    results = data.get('results', {})
    
    report = generate_text_report(results)
    return jsonify({'report': report})


def generate_text_report(results):
    stats = results.get('statistics', {})
    sentiment = results.get('sentiment', {})
    language = results.get('language', {})
    frequent = results.get('most_frequent_words', [])
    longest = results.get('longest_words', [])
    
    report = f"""
╔══════════════════════════════════════════════════════════════╗
║           RAPPORT D'ANALYSE DE TEXTE                         ║
║           Généré le: {results.get('timestamp', 'N/A'):40}║
╚══════════════════════════════════════════════════════════════╝

┌──────────────────────────────────────────────────────────────┐
│  STATISTIQUES GÉNÉRALES                                      │
├──────────────────────────────────────────────────────────────┤
│  Caractères (avec espaces)    : {stats.get('characters_with_spaces', 0):>10}                  │
│  Caractères (sans espaces)    : {stats.get('characters_without_spaces', 0):>10}                  │
│  Nombre de mots               : {stats.get('words', 0):>10}                  │
│  Nombre de phrases            : {stats.get('sentences', 0):>10}                  │
│  Nombre de paragraphes        : {stats.get('paragraphs', 0):>10}                  │
│  Longueur moyenne des mots    : {stats.get('average_word_length', 0):>10}                  │
│  Mots par phrase (moyenne)    : {stats.get('average_sentence_length', 0):>10}                  │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  DÉTECTION DE LANGUE                                         │
├──────────────────────────────────────────────────────────────┤
│  Langue principale: {language.get('main_language', 'Inconnu'):40}│
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  ANALYSE DE SENTIMENT                                        │
├──────────────────────────────────────────────────────────────┤
│  Sentiment: {sentiment.get('sentiment_label', 'N/A')} {sentiment.get('sentiment_emoji', '')}
│  Polarité: {sentiment.get('polarity', 0)} (-1 négatif à +1 positif)
│  Subjectivité: {sentiment.get('subjectivity', 0)} (0 objectif à 1 subjectif)
│  Type: {sentiment.get('subjectivity_label', 'N/A')}
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  MOTS LES PLUS FRÉQUENTS                                     │
├──────────────────────────────────────────────────────────────┤
"""
    for i, (word, count) in enumerate(frequent, 1):
        report += f"│  {i:2}. {word:30} : {count:5} fois             │\n"
    
    report += """└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  MOTS LES PLUS LONGS                                         │
├──────────────────────────────────────────────────────────────┤
"""
    for i, (word, length) in enumerate(longest, 1):
        report += f"│  {i}. {word:35} ({length} lettres)      │\n"
    
    report += """└──────────────────────────────────────────────────────────────┘

══════════════════════════════════════════════════════════════
                    Fin du rapport
══════════════════════════════════════════════════════════════
"""
    return report


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
