import uuid

from app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    username = db.Column(
        db.String(50),
        nullable=False,
        unique=True
    )

    email = db.Column(
        db.String(255),
        unique=True
    )

    phone = db.Column(
        db.String(30)
    )

    password_hash = db.Column(
        db.Text,
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="USER"
    )

    balance = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0.00
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="ACTIVE"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now()
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    sessions = db.relationship(
        "GameSession",
        back_populates="user",
        lazy="selectin"
    )


class PC(db.Model):
    __tablename__ = "pcs"

    id = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    number = db.Column(
        db.Integer,
        nullable=False,
        unique=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    cpu = db.Column(
        db.String(100)
    )

    gpu = db.Column(
        db.String(100)
    )

    ram = db.Column(
        db.String(50)
    )

    monitor = db.Column(
        db.String(100)
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="FREE"
    )

    device_token = db.Column(
        db.UUID(as_uuid=True),
        nullable=False,
        unique=True,
        default=uuid.uuid4
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now()
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    sessions = db.relationship(
        "GameSession",
        back_populates="pc",
        lazy="selectin"
    )


class Tariff(db.Model):
    __tablename__ = "tariffs"

    id = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    duration_minutes = db.Column(
        db.Integer,
        nullable=False
    )

    price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    description = db.Column(
        db.Text
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now()
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    sessions = db.relationship(
        "GameSession",
        back_populates="tariff",
        lazy="selectin"
    )


class GameSession(db.Model):
    __tablename__ = "sessions"

    id = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = db.Column(
        db.BigInteger,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False
    )

    pc_id = db.Column(
        db.BigInteger,
        db.ForeignKey("pcs.id", ondelete="RESTRICT"),
        nullable=False
    )

    booking_id = db.Column(
        db.BigInteger,
        nullable=True
    )

    tariff_id = db.Column(
        db.BigInteger,
        db.ForeignKey("tariffs.id", ondelete="RESTRICT"),
        nullable=False
    )

    started_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now()
    )

    planned_end_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False
    )

    ended_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="ACTIVE"
    )

    total_cost = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0.00
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now()
    )

    user = db.relationship(
        "User",
        back_populates="sessions"
    )

    pc = db.relationship(
        "PC",
        back_populates="sessions"
    )

    tariff = db.relationship(
        "Tariff",
        back_populates="sessions"
    )
