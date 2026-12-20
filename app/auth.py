from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User

auth_bp = Blueprint("auth", __name__)


def admin_required(view_func):
    """Decorator: allow access only to logged-in Admins."""
    @wraps(view_func)
    @login_required
    def wrapped_view(*args, **kwargs):
        if not current_user.is_admin():
            abort(403)  # Forbidden
        return view_func(*args, **kwargs)
    return wrapped_view


def customer_required(view_func):
    """Decorator: allow access only to logged-in Customers."""
    @wraps(view_func)
    @login_required
    def wrapped_view(*args, **kwargs):
        if current_user.role != "customer":
            abort(403)
        return view_func(*args, **kwargs)
    return wrapped_view


@auth_bp.route("/")
def home():
    """Send logged-in users to their own dashboard; others to login."""
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("customer.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("auth.home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return render_template("login.html")

        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password):
            flash("Invalid username or password.", "danger")
            return render_template("login.html")

        if not user.is_active_account:
            flash("Your account has been deactivated. Please contact the administrator.", "warning")
            return render_template("login.html")

        login_user(user)
        flash(f"Welcome back, {user.username}!", "success")
        return redirect(url_for("auth.home"))

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("auth.login"))