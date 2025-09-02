from flask import Flask, render_template, request
import pickle
import numpy as np
import difflib

# Load pickled data
popular_df = pickle.load(open('popular.pkl','rb'))
pt = pickle.load(open('pt.pkl','rb'))
books = pickle.load(open('books.pkl','rb'))
similarity_scores = pickle.load(open('similarity_scores.pkl','rb'))

app = Flask(__name__)

@app.route('/')
def index():
    return render_template(
        'index.html',
        book_name=list(popular_df['Book-Title'].values),
        author=list(popular_df['Book-Author'].values),
        image=list(popular_df['Image-URL-M'].values),
        votes=list(popular_df['num_ratings'].values),
        ratings=list(popular_df['avg_rating'].values)
    )

@app.route('/recommend')
def recommend_ui():
    return render_template('recommend.html')

@app.route('/recommend_books', methods=['POST'])
def recommend_books():
    user_input = request.form.get('user_input', '').strip()

    if not user_input:
        return render_template('recommend.html', error="Please enter a book title.")

    # Step 1: substring match (case-insensitive)
    matches = [title for title in pt.index if user_input.lower() in title.lower()]

    # Step 2: fuzzy match if no substring matches
    if not matches:
        matches = difflib.get_close_matches(user_input, pt.index, n=1, cutoff=0.4)

    if matches:
        user_input = matches[0]  # take the first match
    else:
        return render_template('recommend.html', error=f"Book '{user_input}' not found. Please try again.")

    # Get index of the matched book
    index = np.where(pt.index == user_input)[0][0]

    # Get top 5 similar items (excluding itself)
    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:6]

    # Collect recommendation data
    data = []
    for i in similar_items:
        temp_df = books[books['Book-Title'].str.strip().str.lower() == pt.index[i[0]].strip().lower()].drop_duplicates('Book-Title')

        if temp_df.empty:
            continue

        item = [
            temp_df['Book-Title'].values[0],
            temp_df['Book-Author'].values[0],
            temp_df['Image-URL-M'].values[0]
        ]
        data.append(item)

    if not data:
        return render_template('recommend.html', error="No recommendations found for this book.")

    return render_template('recommend.html', data=data, searched_book=user_input)


if __name__ == '__main__':
    app.run(debug=True)
