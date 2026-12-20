from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.models import Customer

customer_bp = Blueprint("customer", __name__, url_prefix="/customer")


@customer_bp.before_request
@login_required
def restrict_to_customer():
    if current_user.role != "customer":
        return "Forbidden: Customer access only.", 403


@customer_bp.route("/dashboard")
def dashboard():
    customer = Customer.query.filter_by(user_id=current_user.id).first()
    return render_template("customer/dashboard.html", customer=customer)


@customer_bp.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    customer = Customer.query.filter_by(user_id=current_user.id).first()
    if request.method == "POST":
        customer.name = request.form.get("name", customer.name).strip()
        customer.phone = request.form.get("phone", customer.phone).strip()
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("customer.dashboard"))
    return render_template("customer/edit_profile.html", customer=customer)