from flask import Flask, render_template, request, redirect, url_for, session
import random
from questions import QUESTIONS  # Import from separate file

app = Flask(__name__)
app.secret_key = "secret-key"  # change in production


@app.route("/")
def home():
    total_questions = len(QUESTIONS)
    return render_template("home.html", total=total_questions)


@app.route("/start/<mode>")
def start_game(mode):
    session["score"] = {}
    session["correct_count"] = 0
    session["q_index"] = 0

    if mode == "quick":
        session["quiz_questions"] = random.sample(QUESTIONS, min(10, len(QUESTIONS)))
    elif mode == "full":
        session["quiz_questions"] = random.sample(QUESTIONS, len(QUESTIONS))
    else:
        return redirect(url_for("home"))

    return redirect(url_for("question"))


@app.route("/question", methods=["GET", "POST"])
def question():
    quiz_questions = session.get("quiz_questions", [])

    if request.method == "POST":
        selected = request.form.get("option")
        q_index = session["q_index"]

        if selected:
            if selected == quiz_questions[q_index]["answer"]:
                session["correct_count"] += 1
                for country, pts in quiz_questions[q_index]["points"].items():
                    session["score"][country] = session["score"].get(country, 0) + pts
        session["q_index"] += 1

    if session["q_index"] >= len(quiz_questions):
        return redirect(url_for("result"))

    question_data = quiz_questions[session["q_index"]]
    return render_template("question.html", q=question_data, index=session["q_index"] + 1, total=len(quiz_questions))


@app.route("/result")
def result():
    quiz_questions = session.get("quiz_questions", [])
    if not session["score"]:
        return render_template("result.html", country="Unknown", correct=0, total=len(quiz_questions))

    guessed_country = max(session["score"], key=session["score"].get)
    correct_count = session["correct_count"]
    total_questions = len(quiz_questions)
    return render_template("result.html", country=guessed_country, correct=correct_count, total=total_questions)


if __name__ == "__main__":
    app.run(debug=True)
