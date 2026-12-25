from functools import wraps

from flask import Blueprint, abort, redirect, render_template, session

from app import db
from app.models import GameSession, PC, User


admin_bp = Blueprint("admin", __name__)


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return redirect("/login")

        user = db.session.get(User, user_id)
        if not user or user.role != "ADMIN":
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view


@admin_bp.route("/admin")
@admin_required
def dashboard():
    users = User.query.order_by(User.created_at.desc()).all()
    pcs = PC.query.order_by(PC.number.asc()).all()
    active_sessions = (
        GameSession.query
        .filter_by(status="ACTIVE")
        .order_by(GameSession.started_at.desc())
        .all()
    )

    return render_template(
        "admin.html",
        users=users,
        pcs=pcs,
        active_sessions=active_sessions,
    )
