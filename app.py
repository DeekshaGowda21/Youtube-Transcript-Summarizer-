from flask import Flask, render_template, request
from flask_cors import CORS
from youtube_transcript_api import YouTubeTranscriptApi
from transformers import pipeline
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
app = Flask(__name__)
#CORS(app)  # Enable CORS for all routes

@app.route('/')
def index():
    return render_template('nindex.html')

def sentiment_scores(sentence):

    # Create a SentimentIntensityAnalyzer object.
    sid_obj = SentimentIntensityAnalyzer()

    # polarity_scores method of SentimentIntensityAnalyzer object gives a sentiment dictionary.
    # which contains pos, neg, neu, and compound scores.
    sentiment_dict = sid_obj.polarity_scores(sentence)
    
    print("Overall sentiment dictionary is : ", sentiment_dict)
    print("Sentence was rated as ", sentiment_dict['neg']*100, "% Negative")
    print("Sentence was rated as ", sentiment_dict['neu']*100, "% Neutral")
    print("Sentence was rated as ", sentiment_dict['pos']*100, "% Positive")

    print("Sentence Overall Rated As", end=" ")

    # Decide sentiment as positive, negative, or neutral
    return sentiment_dict['compound'] 


@app.route('/summary')
def summary_api():
    url = request.args.get('url', '')
    if not url:
        return "URL parameter is missing", 400
    
    video_id = url.split('=')[-1]
    try:
        transcript = get_transcript(video_id)
        summary = get_summary(transcript)
        
        return summary


    except Exception as e:
        return str(e), 500
    
    return summary, 200

def get_transcript(video_id):
    transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
    transcript = ' '.join([d['text'] for d in transcript_list])
    return transcript

def get_summary(transcript):
    summarizer = pipeline("summarization")
    summary = ''
    for i in range(0, (len(transcript) // 1000) + 1):
        summary_text = summarizer(transcript[i * 1000:(i + 1) * 1000])[0]['summary_text']
        summary = summary + summary_text + ' '
    return summary

if __name__ == '__main__':
    app.run(debug=True)
