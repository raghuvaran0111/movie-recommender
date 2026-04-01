import streamlit as st
import pandas as pd
import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="Movie Recommender", layout="centered")

# Session state for login
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# DB connection
conn = sqlite3.connect("movies.db", check_same_thread=False)
cursor = conn.cursor()

# Load movies
def load_movies():
    return pd.read_sql_query("SELECT * FROM movies", conn)

# Check login
def check_login(username, password):
    cursor.execute(
        "SELECT * FROM admin WHERE username=? AND password=?",
        (username, password)
    )
    return cursor.fetchone()

# Recommendation function
def recommend(movie_name, movies):
    tfidf = TfidfVectorizer(stop_words="english")
    tfidf_matrix = tfidf.fit_transform(movies["overview"])
    similarity = cosine_similarity(tfidf_matrix, tfidf_matrix)

    idx = movies[movies["title"] == movie_name].index[0]
    scores = list(enumerate(similarity[idx]))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)[1:6]
    movie_indices = [i[0] for i in scores]

    return list(movies["title"].iloc[movie_indices])

# Sidebar
mode = st.sidebar.selectbox("Select Mode", ["User", "Admin"])

# ================= ADMIN =================
if mode == "Admin":
    st.title("🔐 Admin Panel")

    if not st.session_state.logged_in:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if check_login(username, password):
                st.session_state.logged_in = True
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid credentials")

    else:
        st.success("Logged in as Admin")

        # LOGOUT BUTTON
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.rerun()

        # ADD MOVIE
        st.subheader("➕ Add Movie")

        with st.form("add_movie_form"):
            new_title = st.text_input("Movie Title")
            new_overview = st.text_area("Overview")

            submitted = st.form_submit_button("Add Movie")

            if submitted:
                if new_title and new_overview:
                    cursor.execute(
                        "INSERT INTO movies (title, overview) VALUES (?, ?)",
                        (new_title, new_overview)
                    )
                    conn.commit()
                    st.success("Movie added!")
                    st.rerun()
                else:
                    st.warning("Please fill all fields")

        # DELETE MOVIE
        st.subheader("🗑 Delete Movie")
        movies = load_movies()
        movie_to_delete = st.selectbox("Select movie", movies["title"])

        if st.button("Delete Movie"):
            cursor.execute(
                "DELETE FROM movies WHERE title=?",
                (movie_to_delete,)
            )
            conn.commit()
            st.success("Movie deleted!")
            st.rerun()

        # SHOW MOVIES
        st.subheader("📋 Current Movies")
        movies = load_movies()
        st.dataframe(movies)

# ================= USER =================
if mode == "User":
    st.title("🎬 Movie Recommendation System")

    movies = load_movies()

    movie_name = st.selectbox("Select a movie:", movies["title"])

    if st.button("Recommend"):
        try:
            results = recommend(movie_name, movies)

            st.markdown("## 🎯 Top Recommendations")

            for i, movie in enumerate(results, start=1):
                st.markdown(f"### {i}️⃣ {movie}")

        except:
            st.error("Something went wrong")