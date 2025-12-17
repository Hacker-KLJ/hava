from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO, emit
import re, random

app = Flask(__name__)
app.secret_key = "ultimate_secret_chat"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
socketio = SocketIO(app, cors_allowed_origins="*")

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(8), nullable=False)
    age = db.Column(db.String(3), nullable=True)
    color = db.Column(db.String(7), nullable=True)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20))
    text = db.Column(db.Text)
    color = db.Column(db.String(7))

db.create_all()

def random_color():
    return "#"+''.join([random.choice('0123456789ABCDEF') for i in range(6)])

@app.route("/register", methods=["GET","POST"])
def register():
    error = None
    if request.method=="POST":
        u=request.form["username"]
        p=request.form["password"]
        if not re.match(r"^[a-zA-Z]{3,19}$", u):
            error="Username غير صالح"
        elif not re.match(r"^[a-zA-Z0-9]{8}$", p):
            error="Password غير صالح"
        elif User.query.filter_by(username=u).first():
            error="اليوزر موجود"
        else:
            color=random_color()
            db.session.add(User(username=u,password=p,color=color))
            db.session.commit()
            return redirect("/")
    return render_template("register.html", error=error)

@app.route("/", methods=["GET","POST"])
def login():
    error=None
    if request.method=="POST":
        u=request.form["username"]
        p=request.form["password"]
        user=User.query.filter_by(username=u,password=p).first()
        if user:
            session["user"]=user.username
            session["age"]=user.age
            session["color"]=user.color
            return redirect("/chat")
        else:
            error="يوزر او باسورد خاطئ"
    return render_template("login.html", error=error)

@app.route("/chat")
def chat():
    if "user" not in session:
        return redirect("/")
    messages = Message.query.all()
    return render_template("chat.html", user=session["user"], messages=messages)

@app.route("/profile", methods=["GET","POST"])
def profile():
    if "user" not in session:
        return redirect("/")
    user=User.query.filter_by(username=session["user"]).first()
    if request.method=="POST":
        user.age=request.form["age"]
        db.session.commit()
        session["age"]=user.age
    return render_template("profile.html", user=user.username, age=user.age)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@socketio.on("send_message")
def handle_message(data):
    username=session.get("user")
    color=session.get("color","#FF0000")
    text=data["message"].strip()
    if username and text:
        m=Message(username=username,text=text,color=color)
        db.session.add(m)
        db.session.commit()
        emit("receive_message", {"user":username,"text":text,"color":color}, broadcast=True)

if __name__=="__main__":
    socketio.run(app, host="0.0.0.0", port=3000)
