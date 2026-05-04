from flask import Flask, render_template, request, redirect, url_for, session
import pickle
import numpy as np
from supabase_config import supabase
from hashlib import sha256
app = Flask(__name__)
app.secret_key = "secret123"

#creating a object for the class flask
app=Flask(__name__)
app.secret_key='1234'

# temporary user storage
users = {}

# load model
with open('ipl_model.pkl','rb') as f:
    model = pickle.load(f)

def hash_password(password):
    return sha256(password.encode()).hexdigest()
# -----------------------------
# Prediction Function
# -----------------------------
def predict_score(bat_team, bowl_team, runs, wickets, overs, runs_last_5, wickets_last_5):

    temp_array = []

    teams = [
        'Chennai Super Kings',
        'Delhi Daredevils',
        'Kings XI Punjab',
        'Kolkata Knight Riders',
        'Mumbai Indians',
        'Rajasthan Royals',
        'Royal Challengers Bangalore',
        'Sunrisers Hyderabad'
    ]

    # batting team encoding
    for team in teams:
        temp_array.append(1 if bat_team == team else 0)

    # bowling team encoding
    for team in teams:
        temp_array.append(1 if bowl_team == team else 0)

    # numeric values
    temp_array += [runs, wickets, overs, runs_last_5, wickets_last_5]

    temp_array = np.array([temp_array])

    prediction = model.predict(temp_array)[0]

    return int(prediction)


# -----------------------------
# LOGIN PAGE (FIRST PAGE)
# -----------------------------
@app.route('/', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:

            session['user'] = username
            return redirect(url_for('predict_page'))

        return "Invalid Username or Password"

    return render_template('login.html')


# -----------------------------
# REGISTER PAGE
# -----------------------------
@app.route('/register', methods=['GET','POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        users[username] = password

        return redirect(url_for('login'))

    return render_template('register.html')


# -----------------------------
# PREDICT PAGE
# -----------------------------
@app.route('/predict_page')
def predict_page():

    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('predict.html')


# -----------------------------
# PREDICTION RESULT
# -----------------------------
@app.route('/predict', methods=['POST'])
def predict():

    if 'user' not in session:
        return redirect(url_for('login'))

    bat_team = request.form['batting_team']
    bowl_team = request.form['bowling_team']
    runs = int(request.form['runs'])
    wickets = int(request.form['wickets'])
    overs = float(request.form['overs'])
    runs_last_5 = int(request.form['runs_last_5'])
    wickets_last_5 = int(request.form['wickets_last_5'])

    prediction = predict_score(
        bat_team, bowl_team, runs, wickets, overs, runs_last_5, wickets_last_5
    )

    return render_template(
        'predict.html',
        prediction_text=f"Predicted Score: {prediction}"
    )


# -----------------------------
# LOGOUT
# -----------------------------
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect(url_for('login'))


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)