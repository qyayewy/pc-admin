# Заполнение базы тестовыми данными (тарифы, компьютеры, администратор).

from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import PC, Tariff, User

TARIFFS = [
    ("1 час", 60, 200.00, "Игровая сессия на 1 час"),
    ("2 часа", 120, 380.00, "Игровая сессия на 2 часа"),
    ("4 часа", 240, 700.00, "Игровая сессия на 4 часа"),
    ("Ночной", 480, 700.00, "Ночная игровая сессия"),
]

PCS = [
    (1, "STANDARD-01", "Intel Core i5-12400F", "RTX 3060", "16 GB", "24\" 165 Hz"),
    (2, "STANDARD-02", "Intel Core i5-12400F", "RTX 3060", "16 GB", "24\" 165 Hz"),
    (3, "STANDARD-03", "AMD Ryzen 5 5600", "RTX 3060", "16 GB", "24\" 165 Hz"),
    (4, "STANDARD-04", "AMD Ryzen 5 5600", "RTX 3060", "16 GB", "24\" 165 Hz"),
    (5, "PRO-05", "Intel Core i7-13700F", "RTX 4070", "32 GB", "27\" 240 Hz"),
    (6, "PRO-06", "Intel Core i7-13700F", "RTX 4070", "32 GB", "27\" 240 Hz"),
    (7, "VIP-07", "Intel Core i9-14900K", "RTX 4080 Super", "64 GB", "32\" 240 Hz"),
    (8, "VIP-08", "Intel Core i9-14900K", "RTX 4080 Super", "64 GB", "32\" 240 Hz"),
]

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def seed():
    app = create_app()

    with app.app_context():
        created_tariffs = 0
        for name, duration, price, description in TARIFFS:
            exists = Tariff.query.filter_by(duration_minutes=duration).first()
            if exists:
                continue
            db.session.add(
                Tariff(
                    name=name,
                    duration_minutes=duration,
                    price=price,
                    description=description,
                    is_active=True,
                )
            )
            created_tariffs += 1

        created_pcs = 0
        for number, name, cpu, gpu, ram, monitor in PCS:
            exists = PC.query.filter_by(number=number).first()
            if exists:
                continue
            db.session.add(
                PC(
                    number=number,
                    name=name,
                    cpu=cpu,
                    gpu=gpu,
                    ram=ram,
                    monitor=monitor,
                    status="FREE",
                )
            )
            created_pcs += 1

        created_admin = False
        if not User.query.filter_by(username=ADMIN_USERNAME).first():
            db.session.add(
                User(
                    username=ADMIN_USERNAME,
                    password_hash=generate_password_hash(ADMIN_PASSWORD),
                    role="ADMIN",
                )
            )
            created_admin = True

        db.session.commit()

        print(f"Тарифов добавлено: {created_tariffs}")
        print(f"Компьютеров добавлено: {created_pcs}")
        print(f"Администратор создан: {created_admin}")
        print("Всего в базе:")
        print(f"  пользователей: {User.query.count()}")
        print(f"  компьютеров:   {PC.query.count()}")
        print(f"  тарифов:       {Tariff.query.count()}")


if __name__ == "__main__":
    seed()
