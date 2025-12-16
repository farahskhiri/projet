# Analyseur de Texte Avance

## Overview
Professional text analysis tool that examines any document and provides comprehensive statistics including word counts, sentence analysis, most frequent words, longest words, sentiment analysis, language detection, and report generation.

## Features
- Complete character, word, sentence, and paragraph counting
- Most frequent words detection with usage counts
- Longest and shortest words identification
- Word length distribution visualization
- Sentiment analysis (positive/negative/neutral) with polarity scores
- Language detection with probability percentages
- Professional report export (copy or download)

## Tech Stack
- **Backend**: Python with Flask
- **Libraries**: 
  - `collections.Counter` for word frequency analysis
  - `re` (regex) for text parsing
  - `textblob` for sentiment analysis
  - `langdetect` for language detection
- **Frontend**: HTML/CSS/JavaScript with modern responsive design

## Project Structure
```
/
├── main.py              # Flask application with TextAnalyzer class
├── templates/
│   └── index.html       # HTML template (structure)
├── static/
│   ├── css/
│   │   └── style.css    # CSS styles (presentation)
│   └── js/
│       └── app.js       # JavaScript logic (behavior)
├── pyproject.toml       # Python dependencies
└── replit.md            # This documentation
```

## Frontend Architecture
The frontend follows separation of concerns:
- **HTML** (`templates/index.html`): Page structure and content
- **CSS** (`static/css/style.css`): Visual styling and animations
- **JavaScript** (`static/js/app.js`): User interactions and API calls

## Running the Application
The application runs on port 5000 with the command:
```
python main.py
```

## API Endpoints
- `GET /` - Main web interface
- `POST /analyze` - Analyze text (JSON body: `{"text": "..."}`)
- `POST /export` - Generate text report (JSON body: `{"results": {...}}`)

## Recent Changes
- 2025-12-16: Initial creation with full feature set
