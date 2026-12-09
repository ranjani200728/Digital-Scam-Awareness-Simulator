
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)


# DATABASE CREATION
def init_db():
    conn = sqlite3.connect("database.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            score INTEGER,
            total INTEGER
        )
    """)

    conn.commit()
    conn.close()


init_db()


# HOME PAGE
@app.route("/")
def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Digital Scam Awareness Simulator</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #0f172a;
            color: white;
        }

        header {
            padding: 25px 8%;
            background: #111827;
            border-bottom: 1px solid #334155;
        }

        header h2 {
            color: #38bdf8;
            margin: 0;
        }

        .container {
            max-width: 850px;
            margin: 60px auto;
            padding: 20px;
        }

        .card {
            background: #1e293b;
            padding: 35px;
            border-radius: 18px;
            text-align: center;
            border: 1px solid #334155;
        }

        h1 {
            color: #38bdf8;
            font-size: 32px;
        }

        p {
            color: #cbd5e1;
            line-height: 1.7;
        }

        .message {
            background: #0f172a;
            padding: 20px;
            border-radius: 12px;
            margin: 25px 0;
            font-size: 18px;
        }

        .name-input {
            padding: 14px;
            width: 80%;
            border-radius: 8px;
            border: none;
            margin: 15px;
            font-size: 16px;
        }

        button {
            padding: 14px 25px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            margin: 8px;
        }

        .start {
            background: #38bdf8;
            color: #0f172a;
            font-weight: bold;
        }

        .scam {
            background: #ef4444;
            color: white;
        }

        .safe {
            background: #22c55e;
            color: white;
        }

        .next {
            background: #38bdf8;
            color: #0f172a;
        }

        #quiz, #result {
            display: none;
        }

        #feedback {
            font-weight: bold;
            margin: 20px 0;
        }

        .score {
            color: #38bdf8;
            font-size: 20px;
        }

    </style>
</head>

<body>

<header>
    <h2>Digital Safety Simulator</h2>
</header>

<div class="container">

    <div class="card" id="home">

        <h1>Digital Scam Awareness Simulator</h1>

        <p>
            Learn how to identify online scams and protect
            your personal information.
        </p>

        <input
            type="text"
            id="username"
            placeholder="Enter your name"
            class="name-input"
        >

        <br>

        <button class="start" onclick="startQuiz()">
            Start Simulation
        </button>

    </div>


    <div class="card" id="quiz">

        <h2 id="questionTitle">Scam Awareness Quiz</h2>

        <p id="questionNumber"></p>

        <div class="message" id="message"></div>

        <button class="scam" onclick="answer(true)">
            Scam
        </button>

        <button class="safe" onclick="answer(false)">
            Safe
        </button>

        <p id="feedback"></p>

        <p class="score" id="score"></p>

        <button class="next" id="next"
                onclick="nextQuestion()"
                style="display:none">

            Next Question

        </button>

    </div>


    <div class="card" id="result">

        <h1>Simulation Completed!</h1>

        <h2 id="finalScore"></h2>

        <p id="saveStatus">Saving your score...</p>

        <p>
            Always verify messages before clicking links.
            Never share your OTP or password.
        </p>

        <button class="start" onclick="location.reload()">
            Try Again
        </button>

    </div>

</div>


<script>

    const questions = [

        {
            message: "You won a prize! Click this unknown link to claim it.",
            scam: true,
            explanation: "Unknown prize links may be scams. Do not click them."
        },

        {
            message: "Your bank asks you to share your OTP through a message.",
            scam: true,
            explanation: "Never share your OTP with anyone."
        },

        {
            message: "You visit your bank's official website by typing its address yourself.",
            scam: false,
            explanation: "Using a verified official website is safer."
        },

        {
            message: "A stranger offers you a job and asks for money first.",
            scam: true,
            explanation: "Be careful with job offers that demand payment."
        },

        {
            message: "You receive an unexpected attachment from an unknown sender.",
            scam: true,
            explanation: "Unknown attachments may contain harmful files."
        }

    ];


    let current = 0;
    let score = 0;
    let answered = false;
    let username = "";


    function startQuiz() {

        username = document.getElementById("username").value.trim();

        if (username === "") {
            alert("Please enter your name!");
            return;
        }

        document.getElementById("home").style.display = "none";

        document.getElementById("quiz").style.display = "block";

        showQuestion();

    }


    function showQuestion() {

        answered = false;

        document.getElementById("message").textContent =
            questions[current].message;

        document.getElementById("questionNumber").textContent =
            "Question " + (current + 1) + " of " + questions.length;

        document.getElementById("feedback").textContent = "";

        document.getElementById("score").textContent =
            "Score: " + score;

        document.getElementById("next").style.display = "none";

    }


    function answer(userAnswer) {

        if (answered) return;

        answered = true;

        const correct = userAnswer === questions[current].scam;

        if (correct) {

            score++;

            document.getElementById("feedback").textContent =
                "Correct Answer!";

        } else {

            document.getElementById("feedback").textContent =
                "Incorrect Answer!";

        }

        document.getElementById("feedback").textContent +=
            " " + questions[current].explanation;

        document.getElementById("score").textContent =
            "Score: " + score;

        document.getElementById("next").style.display =
            "inline-block";

    }


    function nextQuestion() {

        current++;

        if (current < questions.length) {

            showQuestion();

        } else {

            document.getElementById("quiz").style.display = "none";

            document.getElementById("result").style.display = "block";

            document.getElementById("finalScore").textContent =
                username + ", Your Score: " +
                score + " / " + questions.length;

            saveScore();

        }

    }


    // SAVE SCORE TO DATABASE

    async function saveScore() {

        try {

            const response = await fetch("/save_score", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    username: username,

                    score: score,

                    total: questions.length

                })

            });

            if (!response.ok) {
                throw new Error("Score saving failed");
            }

            const data = await response.json();

            document.getElementById("saveStatus").textContent =
                data.message;

        } catch (error) {

            document.getElementById("saveStatus").textContent =
                "Unable to save score. Please try again.";

        }

    }

</script>

</body>
</html>
"""


# SAVE SCORE ROUTE
@app.route("/save_score", methods=["POST"])
def save_score():

    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    username = data.get("username")
    score = data.get("score")
    total = data.get("total")

    if not username or score is None or total is None:
        return jsonify({"error": "Missing data"}), 400

    conn = sqlite3.connect("database.db")

    conn.execute(
        "INSERT INTO results (username, score, total) VALUES (?, ?, ?)",
        (username, score, total)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Score saved successfully!"
    })


if __name__ == "__main__":
    app.run(debug=True)
