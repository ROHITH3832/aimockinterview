from flask import Flask, render_template, request, jsonify
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, 
    template_folder='templates',
    static_folder='templates/static',
    static_url_path='/static')

# Initialize Groq client with API key
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Home Page
@app.route("/")
def index():
    return render_template("index.html")

# Generate Question
@app.route("/generate", methods=["POST"])
def generate():
    try:
        role = request.form["role"]
        domain = request.form["domain"]
        level = request.form["level"]

        prompt = f"""
        Act as a professional interviewer.
        Generate ONE interview question for:
        Role: {role}
        Domain: {domain}
        Difficulty: {level}
        Do not provide answer.
        """

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024
        )
        question = response.choices[0].message.content

        return render_template("interview.html", question=question)
    
    except Exception as e:
        error_message = str(e)
        if "quota" in error_message.lower() or "429" in error_message:
            return render_template("error.html", 
                error="API Quota Exceeded", 
                message="Groq API quota has been exceeded. Please try again later."), 429
        elif "api_key" in error_message.lower() or "401" in error_message:
            return render_template("error.html",
                error="Invalid API Key",
                message="Your GROQ_API_KEY is invalid or not set. Please check your .env file."), 401
        else:
            return render_template("error.html",
                error="API Error",
                message=f"Error: {error_message}"), 500

# Evaluate Answer
@app.route("/evaluate", methods=["POST"])
def evaluate():
    try:
        question = request.form["question"]
        answer = request.form["answer"]

        prompt = f"""
        You are an interview evaluator.

        Question:
        {question}

        Candidate Answer:
        {answer}

        Evaluate based on:
        - Technical Accuracy
        - Clarity
        - Confidence
        - Communication

        Provide:
        - Score out of 10
        - Strengths
        - Weaknesses
        - Improvement Tips
        """

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2048
        )
        evaluation = response.choices[0].message.content

        return render_template("result.html", evaluation=evaluation)
    
    except Exception as e:
        error_message = str(e)
        if "quota" in error_message.lower() or "429" in error_message:
            return render_template("error.html",
                error="API Quota Exceeded",
                message="Groq API quota has been exceeded. Please try again later."), 429
        elif "api_key" in error_message.lower() or "401" in error_message:
            return render_template("error.html",
                error="Invalid API Key",
                message="Your GROQ_API_KEY is invalid or not set. Please check your .env file."), 401
        else:
            return render_template("error.html",
                error="API Error",
                message=f"Error: {error_message}"), 500

if __name__ == "__main__":
    app.run(debug=True)
