from flask import Flask, render_template, request, send_file, redirect, url_for, session
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "CHANGE_THIS_SECRET_KEY"

PLAYERS_EXCEL = "players.xlsx"
ADMIN_PASSWORD = "Football123@#"  # Change this!

# Create Excel if not exists
if not os.path.exists(PLAYERS_EXCEL):
    df = pd.DataFrame(columns=["Name", "Jersey Number", "Jersey Size"])
    df.to_excel(PLAYERS_EXCEL, index=False)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    name = request.form["name"].strip()
    jersey = request.form["jersey"].strip()
    size = request.form["size"]

    df = pd.read_excel(PLAYERS_EXCEL)

    # Check if jersey number already taken
    if jersey.isdigit() and int(jersey) in df["Jersey Number"].values:
        return render_template("index.html", message=f"Jersey number {jersey} already taken!")

    # Check if full player name already registered (case-insensitive)
    if df["Name"].str.strip().str.lower().eq(name.lower()).any():
        return render_template("index.html", message=f"Player '{name}' is already registered!")

    # Add new player
    df.loc[len(df.index)] = [name, int(jersey), size]
    df.to_excel(PLAYERS_EXCEL, index=False)

    return render_template("success.html", name=name, jersey=jersey)



@app.route("/players")
def players():
    df = pd.read_excel(PLAYERS_EXCEL)
    return render_template("players.html", players=df.to_dict(orient="records"))


@app.route("/export")
def export():
    if not session.get("is_admin"):
        return redirect(url_for("login"))
    return send_file(PLAYERS_EXCEL, as_attachment=True)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["password"] == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("players"))
        return render_template("login.html", message="Wrong Password")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
