from flask import Flask, render_template, request
from deepface import DeepFace
import os
import uuid

app = Flask(__name__)

# --------- PATHS ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# --------- SONG DATABASE ----------
# Every song has: title, artist, full Spotify URL, and 30s embed URL
# (Hindi + English mix, all with Spotify track embeds)

songs_db = {
    "happy": [
        {
            "title": "Starboy",
            "artist": "The Weeknd",
            "spotify_url": "https://open.spotify.com/track/7MXVkk9YMctZqd1Srtv4MB",
            "embed_url": "https://open.spotify.com/embed/track/7MXVkk9YMctZqd1Srtv4MB"
        },
        {
            "title": "Blinding Lights",
            "artist": "The Weeknd",
            "spotify_url": "https://open.spotify.com/track/0VjIjW4GlUZAMYd2vXMi3b",
            "embed_url": "https://open.spotify.com/embed/track/0VjIjW4GlUZAMYd2vXMi3b"
        },
        {
            "title": "Heat Waves",
            "artist": "Glass Animals",
            "spotify_url": "https://open.spotify.com/track/02MWAaffLxlfxAUY7c5dvx",
            "embed_url": "https://open.spotify.com/embed/track/02MWAaffLxlfxAUY7c5dvx"
        },
        {
            "title": "Sunflower",
            "artist": "Post Malone, Swae Lee",
            "spotify_url": "https://open.spotify.com/track/3KkXRkHbMCARz0aVfEt68P",
            "embed_url": "https://open.spotify.com/embed/track/3KkXRkHbMCARz0aVfEt68P"
        },
        {
            "title": "Calm Down",
            "artist": "Rema, Selena Gomez",
            "spotify_url": "https://open.spotify.com/track/0WtM2NBVQNNJLh6scP13H8",
            "embed_url": "https://open.spotify.com/embed/track/0WtM2NBVQNNJLh6scP13H8"
        },
        {
            "title": "Shape of You",
            "artist": "Ed Sheeran",
            "spotify_url": "https://open.spotify.com/track/7qiZfU4dY1lWllzX7mPBI3",
            "embed_url": "https://open.spotify.com/embed/track/7qiZfU4dY1lWllzX7mPBI3"
        },
        {
            "title": "Excuses",
            "artist": "AP Dhillon, Gurinder Gill",
            "spotify_url": "https://open.spotify.com/track/2KXZNzzd8C2G3x4q8sDOk1",
            "embed_url": "https://open.spotify.com/embed/track/2KXZNzzd8C2G3x4q8sDOk1"
        },
        {
            "title": "Brown Munde",
            "artist": "AP Dhillon, Gurinder Gill, Shinda Kahlon",
            "spotify_url": "https://open.spotify.com/track/5TMLavqGRKNxgzMBrVpC9R",
            "embed_url": "https://open.spotify.com/embed/track/5TMLavqGRKNxgzMBrVpC9R"
        },
        {
            "title": "Na Ja",
            "artist": "Pav Dharia",
            "spotify_url": "https://open.spotify.com/track/5cqAFJxZQzQpIMEQGUPU5S",
            "embed_url": "https://open.spotify.com/embed/track/5cqAFJxZQzQpIMEQGUPU5S"
        },
        {
            "title": "Bom Diggy Diggy",
            "artist": "Zack Knight, Jasmin Walia",
            "spotify_url": "https://open.spotify.com/track/3B3eP2R0F3PLiGfGLwDp8U",
            "embed_url": "https://open.spotify.com/embed/track/3B3eP2R0F3PLiGfGLwDp8U"
        },
    ],

    "sad": [
        {
            "title": "Let Her Go",
            "artist": "Passenger",
            "spotify_url": "https://open.spotify.com/track/2iXdwVdzA0KrI2Q0W9lG2E",
            "embed_url": "https://open.spotify.com/embed/track/2iXdwVdzA0KrI2Q0W9lG2E"
        },
        {
            "title": "Fix You",
            "artist": "Coldplay",
            "spotify_url": "https://open.spotify.com/track/7LVHVU3tWfcxj5aiPFEW4Q",
            "embed_url": "https://open.spotify.com/embed/track/7LVHVU3tWfcxj5aiPFEW4Q"
        },
        {
            "title": "Someone Like You",
            "artist": "Adele",
            "spotify_url": "https://open.spotify.com/track/3j4I0P5g1sE0uKcAg7y6l2",
            "embed_url": "https://open.spotify.com/embed/track/3j4I0P5g1sE0uKcAg7y6l2"
        },
        {
            "title": "Channa Mereya",
            "artist": "Arijit Singh",
            "spotify_url": "https://open.spotify.com/track/3AtSalg8v4z4mG5C0i0sGY",
            "embed_url": "https://open.spotify.com/embed/track/3AtSalg8v4z4mG5C0i0sGY"
        },
        {
            "title": "Kabira",
            "artist": "Arijit Singh, Harshdeep Kaur",
            "spotify_url": "https://open.spotify.com/track/0ZqfnMMAo8JDsJZ3t7lA84",
            "embed_url": "https://open.spotify.com/embed/track/0ZqfnMMAo8JDsJZ3t7lA84"
        },
        {
            "title": "Agar Tum Saath Ho",
            "artist": "Alka Yagnik, Arijit Singh",
            "spotify_url": "https://open.spotify.com/track/4FRW5Nza1Ym91BGV4nFWXI",
            "embed_url": "https://open.spotify.com/embed/track/4FRW5Nza1Ym91BGV4nFWXI"
        },
        {
            "title": "Tum Hi Ho",
            "artist": "Arijit Singh",
            "spotify_url": "https://open.spotify.com/track/1cR8Z8kFGPHEWcs1G2S6GX",
            "embed_url": "https://open.spotify.com/embed/track/1cR8Z8kFGPHEWcs1G2S6GX"
        },
        {
            "title": "Khairiyat",
            "artist": "Arijit Singh",
            "spotify_url": "https://open.spotify.com/track/5EQkF2ELvAT0gk9aTa9bvK",
            "embed_url": "https://open.spotify.com/embed/track/5EQkF2ELvAT0gk9aTa9bvK"
        },
    ],

    "angry": [
        {
            "title": "Believer",
            "artist": "Imagine Dragons",
            "spotify_url": "https://open.spotify.com/track/0pqnGHJpmpxLKifKRmU6WP",
            "embed_url": "https://open.spotify.com/embed/track/0pqnGHJpmpxLKifKRmU6WP"
        },
        {
            "title": "In The End",
            "artist": "Linkin Park",
            "spotify_url": "https://open.spotify.com/track/60a0Rd6pjrkxjPbaKzXjfq",
            "embed_url": "https://open.spotify.com/embed/track/60a0Rd6pjrkxjPbaKzXjfq"
        },
        {
            "title": "Numb",
            "artist": "Linkin Park",
            "spotify_url": "https://open.spotify.com/track/2nLtzopw4rPReszdYBJU6h",
            "embed_url": "https://open.spotify.com/embed/track/2nLtzopw4rPReszdYBJU6h"
        },
        {
            "title": "Radioactive",
            "artist": "Imagine Dragons",
            "spotify_url": "https://open.spotify.com/track/1qUjof1P8r30c1jGwbIhG2",
            "embed_url": "https://open.spotify.com/embed/track/1qUjof1P8r30c1jGwbIhG2"
        },
        {
            "title": "Udd Gaye",
            "artist": "Ritviz",
            "spotify_url": "https://open.spotify.com/track/2w0Jx1lWxuJ6fBdZ6wUe1Z",
            "embed_url": "https://open.spotify.com/embed/track/2w0Jx1lWxuJ6fBdZ6wUe1Z"
        },
        {
            "title": "Do Gallan",
            "artist": "Garry Sandhu",
            "spotify_url": "https://open.spotify.com/track/1wqv3LzpTUN324j6nU5usY",
            "embed_url": "https://open.spotify.com/embed/track/1wqv3LzpTUN324j6nU5usY"
        },
    ],

    "fear": [
        {
            "title": "Lovely",
            "artist": "Billie Eilish, Khalid",
            "spotify_url": "https://open.spotify.com/track/0u2P5u6lvoDfwTYjAADbn4",
            "embed_url": "https://open.spotify.com/embed/track/0u2P5u6lvoDfwTYjAADbn4"
        },
        {
            "title": "bad guy",
            "artist": "Billie Eilish",
            "spotify_url": "https://open.spotify.com/track/2Fxmhks0bxGSBdJ92vM42m",
            "embed_url": "https://open.spotify.com/embed/track/2Fxmhks0bxGSBdJ92vM42m"
        },
        {
            "title": "Raabta",
            "artist": "Arijit Singh",
            "spotify_url": "https://open.spotify.com/track/5uCax9HTNlzGybIStD3vDh",
            "embed_url": "https://open.spotify.com/embed/track/5uCax9HTNlzGybIStD3vDh"
        },
        {
            "title": "Ae Dil Hai Mushkil (Title Track)",
            "artist": "Arijit Singh",
            "spotify_url": "https://open.spotify.com/track/11pEKMLmavDu8fxOB5QjbQ",
            "embed_url": "https://open.spotify.com/embed/track/11pEKMLmavDu8fxOB5QjbQ"
        },
    ],

    "surprise": [
        {
            "title": "Thunder",
            "artist": "Imagine Dragons",
            "spotify_url": "https://open.spotify.com/track/1zB4vmk8tFRmM9UULNzbLB",
            "embed_url": "https://open.spotify.com/embed/track/1zB4vmk8tFRmM9UULNzbLB"
        },
        {
            "title": "Unstoppable",
            "artist": "Sia",
            "spotify_url": "https://open.spotify.com/track/4xqrdfXkTW4T0RauPLv3WA",
            "embed_url": "https://open.spotify.com/embed/track/4xqrdfXkTW4T0RauPLv3WA"
        },
        {
            "title": "Hall of Fame",
            "artist": "The Script, will.i.am",
            "spotify_url": "https://open.spotify.com/track/6RUKPb4LETWmmr3iAEQktW",
            "embed_url": "https://open.spotify.com/embed/track/6RUKPb4LETWmmr3iAEQktW"
        },
        {
            "title": "Na Ja",
            "artist": "Pav Dharia",
            "spotify_url": "https://open.spotify.com/track/5cqAFJxZQzQpIMEQGUPU5S",
            "embed_url": "https://open.spotify.com/embed/track/5cqAFJxZQzQpIMEQGUPU5S"
        },
    ],

    "disgust": [
        {
            "title": "Hate Me",
            "artist": "Ellie Goulding, Juice WRLD",
            "spotify_url": "https://open.spotify.com/track/2iUXsYOEPhVqEBwsqP70rE",
            "embed_url": "https://open.spotify.com/embed/track/2iUXsYOEPhVqEBwsqP70rE"
        },
        {
            "title": "Heartless",
            "artist": "Kanye West",
            "spotify_url": "https://open.spotify.com/track/3X9nJv3P0krlkK2pCk6soJ",
            "embed_url": "https://open.spotify.com/embed/track/3X9nJv3P0krlkK2pCk6soJ"
        },
        {
            "title": "Without Me",
            "artist": "Halsey",
            "spotify_url": "https://open.spotify.com/track/1R0a2iXumgCiFb7HEZ7gUE",
            "embed_url": "https://open.spotify.com/embed/track/1R0a2iXumgCiFb7HEZ7gUE"
        },
        {
            "title": "Haaye Oye",
            "artist": "Qaran, Ash King",
            "spotify_url": "https://open.spotify.com/track/2YxHqvQ29KqSdzPgSdykBl",
            "embed_url": "https://open.spotify.com/embed/track/2YxHqvQ29KqSdzPgSdykBl"
        },
    ],

    "neutral": [
        {
            "title": "Starboy",
            "artist": "The Weeknd",
            "spotify_url": "https://open.spotify.com/track/7MXVkk9YMctZqd1Srtv4MB",
            "embed_url": "https://open.spotify.com/embed/track/7MXVkk9YMctZqd1Srtv4MB"
        },
        {
            "title": "Heat Waves",
            "artist": "Glass Animals",
            "spotify_url": "https://open.spotify.com/track/02MWAaffLxlfxAUY7c5dvx",
            "embed_url": "https://open.spotify.com/embed/track/02MWAaffLxlfxAUY7c5dvx"
        },
        {
            "title": "Sunflower",
            "artist": "Post Malone, Swae Lee",
            "spotify_url": "https://open.spotify.com/track/3KkXRkHbMCARz0aVfEt68P",
            "embed_url": "https://open.spotify.com/embed/track/3KkXRkHbMCARz0aVfEt68P"
        },
        {
            "title": "Calm Down",
            "artist": "Rema",
            "spotify_url": "https://open.spotify.com/track/0WtM2NBVQNNJLh6scP13H8",
            "embed_url": "https://open.spotify.com/embed/track/0WtM2NBVQNNJLh6scP13H8"
        },
        {
            "title": "Shape of You",
            "artist": "Ed Sheeran",
            "spotify_url": "https://open.spotify.com/track/7qiZfU4dY1lWllzX7mPBI3",
            "embed_url": "https://open.spotify.com/embed/track/7qiZfU4dY1lWllzX7mPBI3"
        },
        {
            "title": "Insane",
            "artist": "AP Dhillon, Gurinder Gill",
            "spotify_url": "https://open.spotify.com/track/1tBqL5HnZ3YdR2lIb8J1hG",
            "embed_url": "https://open.spotify.com/embed/track/1tBqL5HnZ3YdR2lIb8J1hG"
        },
        {
            "title": "Pasoori",
            "artist": "Ali Sethi, Shae Gill",
            "spotify_url": "https://open.spotify.com/track/0vW8ZfRn7F2ZfVdO2f0e5H",
            "embed_url": "https://open.spotify.com/embed/track/0vW8ZfRn7F2ZfVdO2f0e5H"
        },
    ],
}


# --------- ROUTES ----------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return render_template(
            "result.html",
            error="No file uploaded.",
            songs=[],
            emotion="Unknown",
            image_path=None,
            current_track=None,
        )

    file = request.files["image"]

    if file.filename.strip() == "":
        return render_template(
            "result.html",
            error="Empty file selected.",
            songs=[],
            emotion="Unknown",
            image_path=None,
            current_track=None,
        )

    # ---- Save file ----
    unique_name = f"{uuid.uuid4().hex}.jpg"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(save_path)

    # ---- DeepFace emotion detection ----
    try:
        analysis = DeepFace.analyze(
            img_path=save_path,
            actions=["emotion"],
            enforce_detection=False,
            detector_backend="mtcnn",
        )

        # DeepFace can return list OR dict
        if isinstance(analysis, list):
            analysis = analysis[0]

        dominant_emotion = analysis.get("dominant_emotion", "neutral")
    except Exception as e:
        print("DeepFace error:", e)
        dominant_emotion = "neutral"

    # Normalize key for our DB
    dominant_emotion = (dominant_emotion or "neutral").lower()
    if dominant_emotion not in songs_db:
        dominant_emotion = "neutral"

    emotion_songs = songs_db.get(dominant_emotion, songs_db["neutral"])

    # default track for player (first song)
    current_track = emotion_songs[0] if emotion_songs else None

    # image path for <img src="...">
    web_image_path = f"/static/uploads/{unique_name}"

    return render_template(
        "result.html",
        emotion=dominant_emotion.capitalize(),
        songs=emotion_songs,
        image_path=web_image_path,
        current_track=current_track,
        error=None,
    )


if __name__ == "__main__":
    # keep debug=True for now while testing
    app.run(debug=True)
