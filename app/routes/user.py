from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify, render_template, request, session, redirect

from app import db
from app.models import GameSession, PC, Tariff, User

user_bp = Blueprint("user", __name__)


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)


def session_to_dict(game_session):
    return {
        "id": game_session.id,
        "pc": {
            "id": game_session.pc.id,
            "number": game_session.pc.number,
            "name": game_session.pc.name,
        },
        "tariff": {
            "id": game_session.tariff.id,
            "name": game_session.tariff.name,
            "duration_minutes": game_session.tariff.duration_minutes,
            "price": float(game_session.tariff.price),
        },
        "started_at": game_session.started_at.isoformat(),
        "planned_end_at": game_session.planned_end_at.isoformat(),
        "status": game_session.status,
        "total_cost": float(game_session.total_cost),
    }

@user_bp.route("/dashboard")
def dashboard():
    user = get_current_user()

    if not user:
        return redirect("/login")

    active_session = (
        GameSession.query
        .filter_by(user_id=user.id, status="ACTIVE")
        .order_by(GameSession.started_at.desc())
        .first()
    )
    tariffs = (
        Tariff.query
        .filter_by(is_active=True)
        .order_by(Tariff.duration_minutes.asc())
        .all()
    )
    history = (
        GameSession.query
        .filter(
            GameSession.user_id == user.id,
            GameSession.status != "ACTIVE",
        )
        .order_by(GameSession.created_at.desc())
        .limit(5)
        .all()
    )
    
    return render_template(
        "dashboard.html",
        user=user,
        active_session=active_session,
        tariffs=tariffs,
        history=history,
    )


@user_bp.route("/api/balance/top-up", methods=["POST"])
def top_up_balance():
    user = get_current_user()
    if not user:
        return jsonify({"error": "Необходима авторизация"}), 401

    data = request.get_json(silent=True) or {}
    try:
        amount = Decimal(str(data.get("amount", ""))).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return jsonify({"error": "Укажите корректную сумму"}), 400

    if amount <= 0 or amount > Decimal("100000"):
        return jsonify({"error": "Сумма должна быть от 1 до 100000 рублей"}), 400

    user.balance += amount
    db.session.commit()

    return jsonify({
        "message": "Баланс пополнен",
        "balance": float(user.balance),
    }), 200


@user_bp.route("/api/sessions/start", methods=["POST"])
def start_session():
    user = get_current_user()
    if not user:
        return jsonify({"error": "Необходима авторизация"}), 401

    active_session = GameSession.query.filter_by(
        user_id=user.id,
        status="ACTIVE",
    ).first()
    if active_session:
        return jsonify({"error": "У вас уже есть активная сессия"}), 409

    data = request.get_json(silent=True) or {}
    try:
        tariff_id = int(data.get("tariff_id"))
    except (TypeError, ValueError):
        return jsonify({"error": "Не выбран тариф"}), 400

    tariff = Tariff.query.filter_by(id=tariff_id, is_active=True).first()
    if not tariff:
        return jsonify({"error": "Тариф не найден"}), 404

    if user.balance < tariff.price:
        return jsonify({
            "error": "Недостаточно средств",
            "required": float(tariff.price),
            "balance": float(user.balance),
        }), 400

    pc = (
        PC.query
        .filter_by(status="FREE")
        .order_by(PC.number.asc())
        .with_for_update()
        .first()
    )
    if not pc:
        return jsonify({"error": "Свободных компьютеров нет"}), 409

    now = datetime.now(timezone.utc)
    game_session = GameSession(
        user_id=user.id,
        pc_id=pc.id,
        tariff_id=tariff.id,
        started_at=now,
        planned_end_at=now + timedelta(minutes=tariff.duration_minutes),
        status="ACTIVE",
        total_cost=tariff.price,
    )

    user.balance -= tariff.price
    pc.status = "OCCUPIED"
    db.session.add(game_session)
    db.session.commit()

    return jsonify({
        "message": "Игровая сессия запущена",
        "session": session_to_dict(game_session),
        "balance": float(user.balance),
    }), 201


@user_bp.route("/api/sessions/<int:session_id>/extend", methods=["POST"])
def extend_session(session_id):
    user = get_current_user()
    if not user:
        return jsonify({"error": "Необходима авторизация"}), 401

    game_session = GameSession.query.filter_by(
        id=session_id,
        user_id=user.id,
        status="ACTIVE",
    ).first()
    if not game_session:
        return jsonify({"error": "Активная сессия не найдена"}), 404

    data = request.get_json(silent=True) or {}
    try:
        tariff_id = int(data.get("tariff_id"))
    except (TypeError, ValueError):
        return jsonify({"error": "Не выбран тариф для продления"}), 400

    tariff = Tariff.query.filter_by(id=tariff_id, is_active=True).first()
    if not tariff:
        return jsonify({"error": "Тариф не найден"}), 404
    if user.balance < tariff.price:
        return jsonify({"error": "Недостаточно средств для продления"}), 400

    game_session.planned_end_at += timedelta(minutes=tariff.duration_minutes)
    game_session.total_cost += tariff.price
    user.balance -= tariff.price
    db.session.commit()

    return jsonify({
        "message": "Сессия продлена",
        "session": session_to_dict(game_session),
        "balance": float(user.balance),
    }), 200


@user_bp.route("/api/sessions/<int:session_id>/end", methods=["POST"])
def end_session(session_id):
    user = get_current_user()
    if not user:
        return jsonify({"error": "Необходима авторизация"}), 401

    game_session = GameSession.query.filter_by(
        id=session_id,
        user_id=user.id,
        status="ACTIVE",
    ).first()
    if not game_session:
        return jsonify({"error": "Активная сессия не найдена"}), 404

    game_session.ended_at = datetime.now(timezone.utc)
    game_session.status = "COMPLETED"
    game_session.pc.status = "FREE"
    db.session.commit()

    return jsonify({"message": "Сессия завершена"}), 200
