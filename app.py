from flask import Flask, render_template, request, send_file, redirect, url_for, session
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "strong_secret_key"  # Change this!

PLAYERS_EXCEL = "players.xlsx"
ADMIN_PASSWORD = "admin123"  # Change this password!

if not os.path.exists(PLAYERS_EXCEL):
    df = pd.DataFrame(columns=["Name", "Jersey Number", "Jersey Size"])
    df.to_excel(PLAYERS_EXCEL, index=False)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["POST"])
def register():
    name = request.form["name"]
    jersey = request.form["jersey"]
    size = request.form["size"]

    df = pd.read_excel(PLAYERS_EXCEL)

    if int(jersey) in df["Jersey Number"].values:
        return render_template("index.html", message="Jersey number already taken!")

    df = df.append({"Name": name, "Jersey Number": int(jersey), "Jersey Size": size}, ignore_index=True)
    df.to_excel(PLAYERS_EXCEL, index=False)

    return render_template("success.html", name=name, jersey=jersey)

@app.route("/export_url")
def export():
    if not session.get("is_admin"):
        return redirect(url_for("login"))
    return send_file(PLAYERS_EXCEL, as_attachment=True)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["password"] == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("export"))
        else:
            return "Incorrect password!"
    return render_template("login.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
