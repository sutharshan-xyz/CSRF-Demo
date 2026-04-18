from flask import Flask, render_template, request, redirect, make_response
from databases import init_db
from models import get_user, get_user_by_id, get_user_by_account, get_transactions_for_account, create_user, update_balance
from auth import verify_password, generate_token, decode_token, hash_password
from utils import generate_csrf_token

app = Flask(__name__)
try:
    init_db()
except Exception as e:
    print(f"Warning: Could not initialize database: {e}")
    print("Database will be initialized on first use.")


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = get_user(username)

        if user and verify_password(password, user["password"]):
            token = generate_token(user["id"])
            csrf_token = generate_csrf_token()
            resp = make_response(redirect("/dashboard"))
            resp.set_cookie("token_secure", token, httponly=True, samesite="Strict")
            resp.set_cookie("csrf_secure", csrf_token, httponly=True, samesite="Strict")
            return resp

    return render_template("login.html", app_label="Secure App", app_port=5001)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        account_number_raw = request.form.get("account_number")

        if not username or not password or not account_number_raw:
            return "Username, password, and account number are required", 400

        try:
            account_number = int(account_number_raw)
        except ValueError:
            return "Account number must be a number", 400

        if get_user(username):
            return "Username already exists", 400

        if get_user_by_account(account_number):
            return "Account number already exists", 400

        create_user(username, hash_password(password), account_number)
        return redirect("/")

    return render_template("signup.html", app_label="Secure App", app_port=5001)


@app.route("/dashboard")
def dashboard():
    token = request.cookies.get("token_secure")
    if not token:
        return redirect("/")

    try:
        user_id = decode_token(token)["user_id"]
    except Exception:
        return redirect("/")

    current_user = get_user_by_id(user_id)
    if not current_user:
        return redirect("/")

    transactions = get_transactions_for_account(current_user["account_number"])
    csrf_token = request.cookies.get("csrf_secure")

    return render_template(
        "dashboard.html",
        app_label="Secure Dashboard",
        app_port=5001,
        username=current_user["username"],
        account_number=current_user["account_number"],
        balance=current_user["balance"],
        transactions=transactions,
        csrf_token=csrf_token,
    )


@app.route("/transfer", methods=["POST"])
def transfer():
    token = request.cookies.get("token_secure")
    if not token:
        return redirect("/")

    csrf_cookie = request.cookies.get("csrf_secure")
    csrf_form = request.form.get("csrf_token")

    if csrf_cookie != csrf_form:
        return "Blocked: CSRF detected"

    try:
        sender_id = decode_token(token)["user_id"]
    except Exception:
        return redirect("/")

    sender_user = get_user_by_id(sender_id)
    if not sender_user:
        return redirect("/")

    receiver_raw = request.form.get("receiver_id")
    amount_raw = request.form.get("amount")

    if not receiver_raw or not amount_raw:
        return "Missing receiver or amount", 400

    try:
        receiver_account = int(receiver_raw)
        amount = int(amount_raw)
    except ValueError:
        return "Invalid receiver or amount", 400

    if amount <= 0:
        return "Invalid transfer amount", 400

    if amount > sender_user["balance"]:
        return "Insufficient balance", 400

    receiver_user = get_user_by_account(receiver_account)
    if not receiver_user:
        return "Receiver account not found", 400

    update_balance(sender_user["account_number"], receiver_account, amount)
    return "Transfer Completed Securely"


@app.route("/logout")
def logout():
    resp = make_response(redirect("/"))
    resp.set_cookie("token_secure", "", expires=0)
    resp.set_cookie("csrf_secure", "", expires=0)
    return resp


if __name__ == "__main__":
    app.run(port=5001)
