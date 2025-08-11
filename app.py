from flask import Flask, render_template, request, redirect, url_for, session
import random
from questions import QUESTIONS  # Your questions.py file

app = Flask(__name__)
app.secret_key = "secret-key"  # change in production


# Prevent browser caching to avoid back button issues
@app.after_request
def add_header(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.route("/")
def home():
    total_questions = len(QUESTIONS)
    return render_template("home.html", total=total_questions)


@app.route("/start/<mode>")
def start_game(mode):
    for key in ["score", "correct_count", "q_index", "quiz_question_indexes"]:
        session.pop(key, None)

    total_questions = len(QUESTIONS)

    if mode == "quick":
        selected_indexes = random.sample(range(total_questions), min(10, total_questions))
    elif mode == "full":
        selected_indexes = list(range(total_questions))  # all question indexes in order
    else:
        return redirect(url_for("home"))

    session["quiz_question_indexes"] = selected_indexes
    session["score"] = {}
    session["correct_count"] = 0
    session["q_index"] = 0

    return redirect(url_for("question"))


@app.route("/question", methods=["GET", "POST"])
def question():
    indexes = session.get("quiz_question_indexes", [])
    if not indexes:
        return redirect(url_for("home"))

    q_index = session.get("q_index", 0)

    if request.method == "POST":
        selected = request.form.get("option")
        if selected and q_index < len(indexes):
            question_obj = QUESTIONS[indexes[q_index]]
            if selected == question_obj["answer"]:
                session["correct_count"] = session.get("correct_count", 0) + 1
                scores = session.get("score", {})
                for country, pts in question_obj["points"].items():
                    scores[country] = scores.get(country, 0) + pts
                session["score"] = scores

            q_index += 1
            session["q_index"] = q_index

        if q_index >= len(indexes):
            return redirect(url_for("result"))

    if q_index >= len(indexes):
        return redirect(url_for("result"))

    question_data = QUESTIONS[indexes[q_index]]
    return render_template(
        "question.html",
        q=question_data,
        index=q_index + 1,
        total=len(indexes),
    )


@app.route("/result")
def result():
    indexes = session.get("quiz_question_indexes", [])
    if not indexes:
        return redirect(url_for("home"))

    score = session.get("score", {})
    if not score:
        return render_template("result.html", country="Unknown", correct=0, total=len(indexes))

    guessed_country = max(score, key=score.get)
    correct_count = session.get("correct_count", 0)
    total_questions = len(indexes)

    return render_template(
        "result.html",
        country=guessed_country,
        correct=correct_count,
        total=total_questions,
    )


if __name__ == "__main__":
    app.run(debug=True)
