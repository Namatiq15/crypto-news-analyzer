from flask import Flask, request, render_template_string
import requests
from bs4 import BeautifulSoup
from textblob import TextBlob

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Crypto News Analyzer</title>
    <style>
        body { background: #0a0e17; color: white; font-family: Arial; padding: 30px; }
        .container { max-width: 700px; margin: auto; background: #1a1f35; padding: 25px; border-radius: 10px; }
        input[type="text"] { width: 70%; padding: 12px; margin: 10px 0; border: none; border-radius: 5px; }
        button { padding: 12px 25px; background: #3a86ff; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        .result { margin-top: 25px; padding: 20px; background: #2a2f45; border-radius: 8px; }
        .score-positive { color: #4cd964; font-weight: bold; }
        .score-negative { color: #ff3b30; font-weight: bold; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Crypto News Analyzer</h1>
        <p>Paste a cryptocurrency news URL below. Get instant sentiment & bias analysis.</p>
        <form method="POST" action="/analyze">
            <input type="text" name="url" placeholder="https://cointelegraph.com/news/bitcoin-..." required>
            <button type="submit">Analyze Article</button>
        </form>
        {% if result %}
        <div class="result">
            <h3>📊 Analysis Results:</h3>
            <p><strong>Sentiment Score:</strong> 
                <span class="{% if result.sentiment_score >= 0 %}score-positive{% else %}score-negative{% endif %}">
                    {{ result.sentiment_score }}/10
                </span>
            </p>
            <p><strong>Bias Detected:</strong> {{ result.bias }}</p>
            <p><strong>Summary:</strong> {{ result.summary }}</p>
            <p><strong>Sample Text:</strong> <em>{{ result.sample }}</em></p>
            <hr>
            <a href="/">← Analyze another</a>
        </div>
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET'])
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/analyze', methods=['POST'])
def analyze():
    url = request.form['url']
    
    try:
        # 1. Fetch the webpage
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 2. Extract text from paragraphs
        paragraphs = soup.find_all('p')
        text = ' '.join([p.get_text() for p in paragraphs[:10]])  # First 10 paragraphs
        sample_text = text[:300] + '...' if len(text) > 300 else text
        
        # 3. Analyze Sentiment with TextBlob
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity  # Returns -1.0 to 1.0
        sentiment_score = round(polarity * 10)  # Convert to -10 to 10
        
        # 4. Simple Bias Detection
        promotional_words = ['revolutionary', 'breakthrough', 'moon', 'skyrocket', 'bullish', 'amazing']
        critical_words = ['scam', 'crash', 'warning', 'fraud', 'bearish', 'dangerous', 'fud']
        
        text_lower = text.lower()
        promo_count = sum(text_lower.count(word) for word in promotional_words)
        critical_count = sum(text_lower.count(word) for word in critical_words)
        
        if promo_count > critical_count:
            bias = "⚠️ Promotional Language Detected"
        elif critical_count > promo_count:
            bias = "⚠️ Critical/Fearful Language Detected"
        else:
            bias = "✅ Relatively Neutral"
        
        # 5. Create Summary
        summary = f"Article appears { 'positive' if polarity > 0.1 else 'negative' if polarity < -0.1 else 'neutral' }. Found {promo_count} promotional terms, {critical_count} critical terms."
        
        result = {
            'sentiment_score': sentiment_score,
            'bias': bias,
            'summary': summary,
            'sample': sample_text
        }
        
        return render_template_string(HTML_TEMPLATE, result=result)
        
    except Exception as e:
        error_result = {
            'sentiment_score': 0,
            'bias': f"Error: {str(e)}",
            'summary': "Could not analyze this URL. Try a different news site.",
            'sample': "Ensure the URL is correct and accessible."
        }
        return render_template_string(HTML_TEMPLATE, result=error_result)

if __name__ == '__main__':
    print("✨ Starting Crypto News Analyzer...")
    print("🌐 Open your browser and go to: http://localhost:5000")
    print("⏹️  Press CTRL+C to stop the server")
    app.run(debug=True, port=5000)