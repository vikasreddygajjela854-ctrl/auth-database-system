from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import User, Customer
from app.auth import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    """Admin dashboard: view all customer accounts."""
    customers = Customer.query.join(User).order_by(User.created_at.desc()).all()
    return render_template("admin_dashboard.html", customers=customers)


@admin_bp.route("/customers/add", methods=["GET", "POST"])
@admin_required
def add_customer():
    """Admin-only route to create a new customer login and profile."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()

        if not username or not password or not name or not email:
            flash("Username, password, name, and email are required.", "danger")
            return render_template("admin_add_customer.html")

        if User.query.filter_by(username=username).first():
            flash(f"Username '{username}' is already taken.", "danger")
            return render_template("admin_add_customer.html")

        if Customer.query.filter_by(email=email).first():
            flash(f"Email '{email}' is already registered.", "danger")
            return render_template("admin_add_customer.html")

        user = User(username=username, role="customer", is_active_account=True)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        customer = Customer(name=name, email=email, phone=phone or None, user_id=user.id)
        db.session.add(customer)
        db.session.commit()

        flash(f"Customer account '{username}' created successfully!", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin_add_customer.html")


@admin_bp.route("/customers/<int:customer_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_customer(customer_id):
    """Update a customer's profile information."""
    customer = db.get_or_404(Customer, customer_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()

        if not name or not email:
            flash("Name and email are required.", "danger")
            return render_template("admin_edit_customer.html", customer=customer)

        existing_email = Customer.query.filter(
            Customer.email == email, Customer.id != customer.id
        ).first()
        if existing_email:
            flash(f"Email '{email}' is already used by another customer.", "danger")
            return render_template("admin_edit_customer.html", customer=customer)

        customer.name = name
        customer.email = email
        customer.phone = phone or None
        db.session.commit()

        flash(f"Updated customer '{customer.name}'.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin_edit_customer.html", customer=customer)


@admin_bp.route("/customers/<int:customer_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_customer_status(customer_id):
    """Activate or deactivate a customer account (blocks/unblocks login)."""
    customer = db.get_or_404(Customer, customer_id)
    customer.user.is_active_account = not customer.user.is_active_account
    db.session.commit()

    status = "activated" if customer.user.is_active_account else "deactivated"
    flash(f"Account '{customer.user.username}' has been {status}.", "info")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/customers/<int:customer_id>/delete", methods=["POST"])
@admin_required
def delete_customer(customer_id):
    """Permanently delete a customer and their login account."""
    customer = db.get_or_404(Customer, customer_id)
    username = customer.user.username
    db.session.delete(customer.user)
    db.session.commit()

    flash(f"Customer account '{username}' deleted.", "warning")
    return redirect(url_for("admin.dashboard"))