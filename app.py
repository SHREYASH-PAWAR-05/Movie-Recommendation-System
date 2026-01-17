# venv\Scripts\activate

import pickle
import difflib
import pandas as pd
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# --- Load pickles (ensure these files exist in project root) ---
movies = pickle.load(open('movies.pkl', 'rb'))   # pandas DataFrame expected
similarity = pickle.load(open('similarity.pkl', 'rb'))  # numpy array / matrix

# If your movies DataFrame doesn't have an 'index' column saved inside,
# ensure we can use its DataFrame index:
if 'index' not in movies.columns:
    movies = movies.reset_index().rename(columns={'index': 'index'})

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend_api():
    data = request.get_json()
    movie_name = data.get('movie', '').strip()
    if not movie_name:
        return jsonify({'error': 'No movie name provided.'}), 400

    list_of_all_titles = movies['title'].tolist()
    find_close_match = difflib.get_close_matches(movie_name, list_of_all_titles, n=1, cutoff=0.4)

    if not find_close_match:
        return jsonify({'error': 'No close match found. Please check spelling.'}), 404

    close_match = find_close_match[0]
    try:
        index_of_movie = int(movies[movies.title == close_match]['index'].values[0])
    except Exception:
        # fallback to DataFrame index if stored index not found
        index_of_movie = movies[movies.title == close_match].index[0]

    similarity_score = list(enumerate(similarity[index_of_movie]))
    sorted_similar_movies = sorted(similarity_score, key=lambda x: x[1], reverse=True)

    # Return top 25 recommendations (skip the movie itself)
    recommended = []
    for i, (movie_idx, score) in enumerate(sorted_similar_movies):
        if movie_idx == index_of_movie:
            continue
        recommended.append({
            'title': str(movies.iloc[movie_idx].title),
            'score': float(score)
        })
        if len(recommended) >= 25:
            break

    return jsonify({
        'input_match': close_match,
        'recommendations': recommended
    })

if __name__ == '__main__':
    app.run(debug=True)



