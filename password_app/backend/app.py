from flask import Flask, jsonify, request
from flask_cors import CORS
import secrets
import string
import re

app = Flask(__name__)
CORS(app)

def calculate_strength(password):
    score = 0
    feedback = []

    if len(password) >= 8:  score += 1
    if len(password) >= 12: score += 1
    if len(password) >= 16: score += 1

    if re.search(r'[a-z]', password): score += 1
    else: feedback.append("Add lowercase letters")

    if re.search(r'[A-Z]', password): score += 1
    else: feedback.append("Add uppercase letters")

    if re.search(r'[0-9]', password): score += 1
    else: feedback.append("Add numbers")

    if re.search(r'[^a-zA-Z0-9]', password): score += 1
    else: feedback.append("Add symbols")

    if len(password) < 8: feedback.append("Make it at least 8 characters")

    if score <= 2:   level = "Weak"
    elif score <= 4: level = "Fair"
    elif score <= 6: level = "Good"
    else:            level = "Strong"

    return {"score": score, "max": 7, "level": level, "tips": feedback}


@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()

    length       = max(4, min(128, int(data.get("length", 16))))
    use_upper    = data.get("uppercase", True)
    use_lower    = data.get("lowercase", True)
    use_digits   = data.get("digits", True)
    use_symbols  = data.get("symbols", True)
    exclude_chars= data.get("exclude", "")
    count        = max(1, min(10, int(data.get("count", 1))))

    charset = ""
    required = []

    if use_upper:
        chars = ''.join(c for c in string.ascii_uppercase if c not in exclude_chars)
        charset += chars
        if chars: required.append(secrets.choice(chars))

    if use_lower:
        chars = ''.join(c for c in string.ascii_lowercase if c not in exclude_chars)
        charset += chars
        if chars: required.append(secrets.choice(chars))

    if use_digits:
        chars = ''.join(c for c in string.digits if c not in exclude_chars)
        charset += chars
        if chars: required.append(secrets.choice(chars))

    if use_symbols:
        chars = ''.join(c for c in "!@#$%^&*()_+-=[]{}|;:,.<>?" if c not in exclude_chars)
        charset += chars
        if chars: required.append(secrets.choice(chars))

    if not charset:
        return jsonify({"error": "Please select at least one character type."}), 400

    passwords = []
    for _ in range(count):
        if len(required) > length:
            required = required[:length]
        remaining = [secrets.choice(charset) for _ in range(length - len(required))]
        pwd_list = required + remaining
        # Shuffle securely
        for i in range(len(pwd_list) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            pwd_list[i], pwd_list[j] = pwd_list[j], pwd_list[i]
        pwd = ''.join(pwd_list)
        passwords.append({
            "password": pwd,
            "strength": calculate_strength(pwd)
        })

    return jsonify({"passwords": passwords, "length": length})


@app.route("/strength", methods=["POST"])
def check_strength():
    data = request.get_json()
    pwd = data.get("password", "")
    return jsonify(calculate_strength(pwd))


if __name__ == "__main__":
    print("\n🔐 Password Generator backend running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
