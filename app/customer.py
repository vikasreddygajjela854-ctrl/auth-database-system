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
    @customer_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    import os
    import secrets
    import smtplib
    import time
    from email.message import EmailMessage
    from flask import session
    from werkzeug.security import generate_password_hash

    customer = Customer.query.filter_by(user_id=current_user.id).first()

    if request.method == "POST":
        action = request.form.get("action")

        if action == "send_otp":
            if not customer or not customer.email:
                flash("No email address found for this account.", "danger")
                return redirect(url_for("customer.change_password"))

            otp_code = f"{secrets.randbelow(1000000):06d}"
            session["pw_otp"] = otp_code
            session["pw_otp_expiry"] = time.time() + 600  # 10 minutes

            try:
                mail_user = os.environ.get("MAIL_USERNAME")
                mail_pass = os.environ.get("MAIL_PASSWORD")
                if not mail_user or not mail_pass:
                    raise RuntimeError("MAIL_USERNAME or MAIL_PASSWORD is not set.")

                msg = EmailMessage()
                msg["Subject"] = "Your Password Change OTP"
                msg["From"] = mail_user
                msg["To"] = customer.email
                msg.set_content(
                    f"Your OTP to change your password is: {otp_code}\n\n"
                    "This code will expire in 10 minutes."
                )

                with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                    smtp.login(mail_user, mail_pass)
                    smtp.send_message(msg)

                flash(f"OTP sent to {customer.email}.", "success")
            except Exception as e:
                print("Email error:", e)
                flash("Could not send OTP email. Check email settings.", "danger")

            return redirect(url_for("customer.change_password"))

        if action == "verify_otp":
            entered_otp = request.form.get("otp", "").strip()
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")

            saved_otp = session.get("pw_otp")
            expiry = session.get("pw_otp_expiry", 0)

            if not saved_otp or time.time() > expiry:
                session.pop("pw_otp", None)
                session.pop("pw_otp_expiry", None)
                flash("OTP expired or not requested. Please send a new OTP.", "danger")
            elif entered_otp != saved_otp:
                flash("Invalid OTP. Please try again.", "danger")
            elif len(new_password) < 6:
                flash("New password must be at least 6 characters long.", "warning")
            elif new_password != confirm_password:
                flash("New passwords do not match.", "danger")
            else:
                current_user.password_hash = generate_password_hash(new_password)
                db.session.commit()
                session.pop("pw_otp", None)
                session.pop("pw_otp_expiry", None)
                flash("Password updated successfully!", "success")
                return redirect(url_for("customer.dashboard"))

    otp_sent = bool(session.get("pw_otp")) and time.time() < session.get("pw_otp_expiry", 0)
    return render_template(
        "customer/change_password.html",
        customer=customer,
        otp_sent=otp_sent,
    )