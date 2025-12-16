let currentResults = null;
let currentReport = null;

async function analyzeText() {
    const text = document.getElementById('inputText').value.trim();
    
    if (!text) {
        alert('Veuillez entrer du texte à analyser');
        return;
    }

    const resultsSection = document.getElementById('resultsSection');
    const loading = document.getElementById('loading');
    const resultsContent = document.getElementById('resultsContent');
    
    resultsSection.classList.add('active');
    loading.classList.add('active');
    resultsContent.style.display = 'none';

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });

        const data = await response.json();
        
        if (response.ok) {
            currentResults = data;
            displayResults(data);
            document.getElementById('exportBtn').disabled = false;
        } else {
            alert(data.error || 'Une erreur est survenue');
        }
    } catch (error) {
        alert('Erreur de connexion au serveur');
        console.error(error);
    } finally {
        loading.classList.remove('active');
        resultsContent.style.display = 'block';
    }
}

function displayResults(data) {
    const stats = data.statistics;
    
    document.getElementById('statsGrid').innerHTML = `
        <div class="stat-card">
            <div class="stat-value">${stats.words}</div>
            <div class="stat-label">Mots</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.characters_with_spaces}</div>
            <div class="stat-label">Caractères</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.sentences}</div>
            <div class="stat-label">Phrases</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.paragraphs}</div>
            <div class="stat-label">Paragraphes</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.average_word_length}</div>
            <div class="stat-label">Long. moy. mots</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.average_sentence_length}</div>
            <div class="stat-label">Mots/phrase</div>
        </div>
    `;

    const lang = data.language;
    let langHtml = `<div class="language-badge">🌐 ${lang.main_language}</div>`;
    if (lang.all_detected && lang.all_detected.length > 0) {
        langHtml += '<div class="language-probs">';
        lang.all_detected.forEach(l => {
            langHtml += `
                <div class="lang-prob-item">
                    <span style="min-width: 100px;">${l.name}</span>
                    <div class="lang-prob-bar">
                        <div class="lang-prob-fill" style="width: ${l.probability}%"></div>
                    </div>
                    <span style="min-width: 50px;">${l.probability}%</span>
                </div>
            `;
        });
        langHtml += '</div>';
    }
    document.getElementById('languageSection').innerHTML = langHtml;

    const sentiment = data.sentiment;
    const sentimentClass = sentiment.polarity > 0.1 ? 'positive' : 
                           sentiment.polarity < -0.1 ? 'negative' : 'neutral';
    const polarityPercent = ((sentiment.polarity + 1) / 2) * 100;
    
    document.getElementById('sentimentSection').innerHTML = `
        <div class="sentiment-display">
            <div class="sentiment-emoji">${sentiment.sentiment_emoji}</div>
            <div class="sentiment-details">
                <h3>${sentiment.sentiment_label}</h3>
                <p>Polarité: ${sentiment.polarity} | Subjectivité: ${sentiment.subjectivity}</p>
                <p style="color: #a0aec0; font-size: 0.9rem;">Type: ${sentiment.subjectivity_label}</p>
                <div class="sentiment-bar">
                    <div class="sentiment-fill ${sentimentClass}" style="width: ${polarityPercent}%"></div>
                </div>
            </div>
        </div>
    `;

    let frequentHtml = '';
    data.most_frequent_words.forEach(([word, count]) => {
        frequentHtml += `<span class="word-tag">${word}<span class="word-count">${count}</span></span>`;
    });
    document.getElementById('frequentWords').innerHTML = frequentHtml;

    let longestHtml = '';
    data.longest_words.forEach(([word, length]) => {
        longestHtml += `
            <div class="longest-word-item">
                <span>${word}</span>
                <span class="word-length">${length} lettres</span>
            </div>
        `;
    });
    document.getElementById('longestWords').innerHTML = longestHtml;

    const dist = data.word_length_distribution;
    const maxCount = Math.max(...Object.values(dist));
    let distHtml = '';
    for (const [length, count] of Object.entries(dist)) {
        const height = (count / maxCount) * 100;
        distHtml += `
            <div class="dist-bar" style="height: ${height}%" title="${length} lettres: ${count} mots">
                <span class="dist-label">${length}</span>
            </div>
        `;
    }
    document.getElementById('distributionChart').innerHTML = distHtml;
}

function clearText() {
    document.getElementById('inputText').value = '';
    document.getElementById('resultsSection').classList.remove('active');
    document.getElementById('exportBtn').disabled = true;
    currentResults = null;
}

async function exportReport() {
    if (!currentResults) return;

    try {
        const response = await fetch('/export', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ results: currentResults })
        });

        const data = await response.json();
        currentReport = data.report;
        document.getElementById('reportText').textContent = data.report;
        document.getElementById('reportModal').classList.add('active');
    } catch (error) {
        alert('Erreur lors de la génération du rapport');
        console.error(error);
    }
}

function closeModal() {
    document.getElementById('reportModal').classList.remove('active');
}

function copyReport() {
    navigator.clipboard.writeText(currentReport).then(() => {
        alert('Rapport copié dans le presse-papiers!');
    });
}

function downloadReport() {
    const blob = new Blob([currentReport], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'rapport_analyse_texte.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('reportModal').addEventListener('click', function(e) {
        if (e.target === this) {
            closeModal();
        }
    });
});
