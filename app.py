# from flask import Flask, render_template, request, redirect, url_for, flash, session
# from functools import wraps
# import joblib
# import numpy as np
# from models import User, supabase
# from dotenv import load_dotenv
# import os
# from supabase import create_client

# load_dotenv()

# SUPABASE_URL = os.environ.get("SUPABASE_URL")
# SUPABASE_ANON_KEY = os.environ.get("SUPABASE_KEY")

# app = Flask(__name__)
# app.secret_key = "supersecretkey"

# # Helper to get Supabase client with access token
# def get_user_client():
#     client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
#     token = session.get('access_token')
#     if token:
#         client.postgrest.auth(token)
#     return client

# # Login required decorator
# def login_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if 'user' not in session:
#             return redirect(url_for('login', next=request.url))
#         return f(*args, **kwargs)
#     return decorated_function

# # Current user helper
# def current_user():
#     return session.get('user')

# # Load ML model
# model = joblib.load("disease_predictor_model.pkl")

# # Disease labels and info
# disease_labels = {0: "Thalassemia", 1: "Hemophilia", 2: "Breast Cancer", 3: "Sickle Cell Anemia", 4: "Cystic Fibrosis"}
# disease_info = [
#     {"id": 0, "name": "Thalassemia", "description": "A blood disorder...", "inheritance_pattern": "Autosomal recessive", "gene_involved": "HBB, HBA1, HBA2", "prevalence": "Common in Mediterranean, South Asian populations", "symptoms": ["Fatigue", "Pale skin", "Shortness of breath"], "risk_factors": ["Family history", "Certain ethnic backgrounds"]},
#     {"id": 1, "name": "Hemophilia", "description": "A disorder in which blood doesn't clot normally.", "inheritance_pattern": "X-linked recessive", "gene_involved": "F8, F9", "prevalence": "Rare, mostly males", "symptoms": ["Excessive bleeding", "Easy bruising", "Joint pain"], "risk_factors": ["Family history", "Male gender"]},
#     {"id": 2, "name": "Breast Cancer", "description": "A cancer that forms in the cells of the breasts.", "inheritance_pattern": "Multifactorial", "gene_involved": "BRCA1, BRCA2", "prevalence": "Common worldwide", "symptoms": ["Lump in breast", "Change in breast shape", "Skin changes"], "risk_factors": ["Family history", "BRCA mutations", "Age"]},
#     {"id": 3, "name": "Sickle Cell Anemia", "description": "A group of inherited red blood cell disorders.", "inheritance_pattern": "Autosomal recessive", "gene_involved": "HBB", "prevalence": "Common in African, Mediterranean populations", "symptoms": ["Pain episodes", "Anemia", "Swelling in hands/feet"], "risk_factors": ["Family history", "Certain ethnic backgrounds"]},
#     {"id": 4, "name": "Cystic Fibrosis", "description": "A disorder that causes severe damage to the lungs and digestive system.", "inheritance_pattern": "Autosomal recessive", "gene_involved": "CFTR", "prevalence": "Rare, mostly Caucasians", "symptoms": ["Persistent cough", "Frequent lung infections", "Poor growth"], "risk_factors": ["Family history", "Northern European descent"]}
# ]

# # ------------------ Routes ------------------

# @app.route("/login", methods=["GET", "POST"])
# def login():
#     if 'user' in session:
#         return redirect(url_for('home'))

#     if request.method == "POST":
#         email = request.form.get('email')
#         password = request.form.get('password')
#         try:
#             auth_response = User.login(email, password)
#             if auth_response:
#                 session['access_token'] = auth_response['access_token']
#                 user_data = User.get_user_by_id(auth_response['user'].id, token=session['access_token'])
#                 session['user'] = user_data
#                 next_page = request.args.get('next')
#                 return redirect(next_page or url_for('home'))
#             else:
#                 flash('Invalid email or password', 'error')
#         except Exception as e:
#             flash(f"Login error: {str(e)}", 'error')

#     return render_template('login.html')


# @app.route("/signup", methods=["GET", "POST"])
# def signup():
#     if 'user' in session:
#         return redirect(url_for('home'))

#     if request.method == "POST":
#         username = request.form.get('username')
#         email = request.form.get('email')
#         password = request.form.get('password')
#         confirm_password = request.form.get('confirm_password')
#         first_name = request.form.get('first_name')
#         last_name = request.form.get('last_name')

#         if password != confirm_password:
#             flash('Passwords do not match', 'error')
#             return render_template('signup.html')

#         try:
#             result = User.create_user(email, password, username, first_name, last_name)
#             if result:
#                 flash('Registration successful! Please login.', 'success')
#                 return redirect(url_for('login'))
#             else:
#                 flash('Error creating user', 'error')
#         except Exception as e:
#             flash(f"Signup error: {str(e)}", 'error')

#     return render_template('signup.html')


# @app.route("/logout")
# @login_required
# def logout():
#     User.logout()
#     session.pop('user', None)
#     session.pop('access_token', None)
#     return redirect(url_for('home'))


# @app.route("/")
# @login_required
# def home():
#     return render_template("home.html")


# @app.route("/diseases")
# @login_required
# def diseases():
#     return render_template("disease_explorer.html", diseases=disease_info)


# @app.route("/disease/<int:id>")
# @login_required
# def disease_detail(id):
#     disease = next((d for d in disease_info if d["id"] == id), None)
#     if not disease:
#         flash("Disease not found.", "error")
#         return redirect(url_for("diseases"))
#     return render_template("disease_detail.html", disease=disease)


# @app.route("/predict", methods=["GET", "POST"])
# @login_required
# def predict():
#     result = None
#     prediction = None
#     probability = None
#     form_data = None

#     if request.method == "POST":
#         try:
#             # Collect and normalize features
#             age = float(request.form.get("age", 0)) / 100
#             gender = int(request.form.get("gender", 1))
#             family_history = int(request.form.get("family_history", 0))
#             hemoglobin = min(float(request.form.get("hemoglobin", 0)), 1.0)
#             fetal_hemoglobin = min(float(request.form.get("fetal_hemoglobin", 0)), 1.0)
#             rdw_cv = min(float(request.form.get("rdw_cv", 0)), 1.0)
#             serum_ferritin = min(float(request.form.get("serum_ferritin", 0)), 1.0)
#             brca1_expression = min(float(request.form.get("brca1_expression", 0)), 1.0)
#             p53_mutation = int(request.form.get("p53_mutation", 0))
#             sweat_chloride = min(float(request.form.get("sweat_chloride", 0)), 1.0)
#             sickled_rbc = min(float(request.form.get("sickled_rbc_percent", 0)), 1.0)
#             il6_level = min(float(request.form.get("il6_level", 0)), 1.0)

#             features = [age, gender, family_history, hemoglobin, fetal_hemoglobin, rdw_cv,
#                         serum_ferritin, brca1_expression, p53_mutation, sweat_chloride,
#                         sickled_rbc, il6_level]
#             X = np.array(features).reshape(1, -1)

#             proba_all = model.predict_proba(X)[0]
#             pred = model.predict(X)[0]

#             # Prevent male breast cancer
#             if gender == 1 and disease_labels.get(pred) == "Breast Cancer":
#                 bc_idx = [k for k, v in disease_labels.items() if v == "Breast Cancer"]
#                 if bc_idx:
#                     proba_all[bc_idx[0]] = 0
#                     pred = int(np.argmax(proba_all))

#             probability = proba_all[pred]
#             prediction = pred
#             result = True
#             form_data = request.form

#         except Exception as e:
#             flash(f"Prediction error: {str(e)}", "error")

#     return render_template("predict.html",
#                            result=result,
#                            prediction=prediction,
#                            probability=probability,
#                            form_data=form_data,
#                            disease_labels=disease_labels,
#                            disease_info=disease_info)


# @app.route("/contact", methods=["GET", "POST"])
# @login_required
# def contact():
#     success = False
#     name = ""
#     email = ""
#     if 'user' in session:
#         name = f"{session['user'].get('first_name','')} {session['user'].get('last_name','')}".strip()
#         email = session['user'].get('email','')

#     if request.method == "POST":
#         try:
#             subject = request.form.get("subject")
#             message = request.form.get("message")
#             user_id = session['user']['id']
#             name = request.form.get("name", name)
#             email = request.form.get("email", email)

#             user_client = get_user_client()
#             user_client.table('contact_messages').insert({
#                 "user_id": user_id,
#                 "subject": subject,
#                 "message": message,
#                 "email": email,
#                 "name": name
#             }).execute()

#             success = True
#             flash("Your message has been sent successfully!", "success")
#         except Exception as e:
#             flash(f"Contact error: {str(e)}", "error")

#     return render_template("contact.html", success=success, name=name, email=email)


# if __name__ == "__main__":
#     app.run(debug=True)
# from flask import Flask, render_template, request, redirect, url_for, flash, session
# from functools import wraps
# import joblib
# import numpy as np
# import os

# app = Flask(__name__)
# app.secret_key = "supersecretkey"

# # ---------------- LOGIN REQUIRED ----------------
# def login_required(f):
#     @wraps(f)
#     def decorated(*args, **kwargs):
#         if "user" not in session:
#             return redirect(url_for("login"))
#         return f(*args, **kwargs)
#     return decorated

# # ---------------- LOAD MODEL ----------------
# model = joblib.load("model/disease_predictor_model.pkl")

# try:
#     scaler = joblib.load("model/scaler.pkl")
# except:
#     scaler = None

# disease_labels = {
#     0: "Thalassemia",
#     1: "Hemophilia",
#     2: "Breast Cancer",
#     3: "Sickle Cell Anemia",
#     4: "Cystic Fibrosis"
# }

# # ---------------- ROUTES ----------------

# @app.route("/")
# @login_required
# def home():
#     return render_template("home.html")


# @app.route("/login", methods=["GET", "POST"])
# def login():
#     if request.method == "POST":
#         # TEMP LOGIN (NO SUPABASE)
#         session["user"] = {"id": 1, "email": "test@test.com"}
#         return redirect(url_for("home"))
#     return render_template("login.html")


# @app.route("/logout")
# def logout():
#     session.clear()
#     return redirect(url_for("login"))


# @app.route("/diseases")
# @login_required
# def diseases():
#     return render_template("disease_explorer.html")


# @app.route("/predict", methods=["GET", "POST"])
# @login_required
# def predict():
#     result = None
#     prediction = None
#     probability = None

#     if request.method == "POST":
#         X = np.array([
#             float(request.form.get("age", 0)),
#             int(request.form.get("gender", 0)),
#             int(request.form.get("family_history", 0)),
#             float(request.form.get("hemoglobin", 0)),
#             float(request.form.get("fetal_hemoglobin", 0)),
#             float(request.form.get("rdw_cv", 0)),
#             float(request.form.get("serum_ferritin", 0)),
#             float(request.form.get("brca1_expression", 0)),
#             int(request.form.get("p53_mutation", 0)),
#             float(request.form.get("sweat_chloride", 0)),
#             float(request.form.get("sickled_rbc_percent", 0)),
#             float(request.form.get("il6_level", 0))
#         ]).reshape(1, -1)

#         if scaler is not None:
#             X = scaler.transform(X)

#         proba = model.predict_proba(X)[0]
#         pred = int(np.argmax(proba))

#         prediction = disease_labels[pred]
#         probability = float(proba[pred])
#         result = True

#     return render_template(
#         "predict.html",
#         result=result,
#         prediction=prediction,
#         probability=probability
#     )

# # ---------------- START ----------------
# if __name__ == "__main__":
#     app.run(port=5001)

# # ---------------- SIGNUP ----------------
# @app.route("/signup", methods=["GET", "POST"])
# def signup():
#     return render_template("signup.html")


# # ---------------- CONTACT ----------------
# @app.route("/contact", methods=["GET", "POST"])
# def contact():
#     return render_template("contact.html")


# # ---------------- DISEASE DETAIL ----------------
# @app.route("/disease/<int:id>")
# def disease_detail(id):
#     return render_template("disease_detail.html", disease_id=id)




from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.secret_key = "testkey"


# ---------------- DISEASE DATA ----------------
disease_info = [
    {
        "id": 0,
        "name": "Thalassemia",
        "description": "A genetic blood disorder affecting hemoglobin production.",
        "inheritance_pattern": "Autosomal Recessive",
        "gene_involved": "HBB",
        "prevalence": "Common in Mediterranean, South Asia",
        "symptoms": ["Fatigue", "Pale skin", "Slow growth"],
        "risk_factors": ["Family history"]
    },
    {
        "id": 1,
        "name": "Hemophilia",
        "description": "A disorder where blood does not clot properly.",
        "inheritance_pattern": "X-linked Recessive",
        "gene_involved": "F8, F9",
        "prevalence": "Rare",
        "symptoms": ["Excessive bleeding", "Joint pain"],
        "risk_factors": ["Family history"]
    },
    {
        "id": 2,
        "name": "Sickle Cell Anemia",
        "description": "Red blood cells become sickle-shaped.",
        "inheritance_pattern": "Autosomal Recessive",
        "gene_involved": "HBB",
        "prevalence": "African & Indian populations",
        "symptoms": ["Pain", "Infections"],
        "risk_factors": ["Family history"]
    },
    {
        "id": 3,
        "name": "Cystic Fibrosis",
        "description": "Affects lungs and digestive system.",
        "inheritance_pattern": "Autosomal Recessive",
        "gene_involved": "CFTR",
        "prevalence": "Caucasians",
        "symptoms": ["Chronic cough", "Poor growth"],
        "risk_factors": ["Family history"]
    }
]

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    return render_template("login.html")

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    return render_template("signup.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    return redirect(url_for("login"))

# ---------------- DISEASES ----------------
@app.route("/diseases")
def diseases():
    return render_template(
        "disease_explorer.html",
        diseases=disease_info
    )

# ---------------- DISEASE DETAIL ----------------
@app.route("/disease/<int:id>")
def disease_detail(id):
    disease = next((d for d in disease_info if d["id"] == id), None)
    if not disease:
        return "Disease not found", 404

    return render_template(
        "disease_detail.html",
        disease=disease
    )


# ---------------- PREDICT ----------------
@app.route("/predict", methods=["GET", "POST"])
def predict():
    return render_template("predict.html")

# ---------------- CONTACT ----------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    return render_template("contact.html")

# ---------------- START ----------------
if __name__ == "__main__":
    app.run(port=5001)
