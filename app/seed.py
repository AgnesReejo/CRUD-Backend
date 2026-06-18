from app.database import SessionLocal
from app.models.user import User, RoleEnum
from app.models.project import Project, StatusEnum
from app.services.auth_service import hash_password


def seed_users(db):
    users_data = [
        {
            "email": "admin@example.com",
            "username": "admin",
            "password": "Admin123",
            "role": RoleEnum.admin,
        },
        {
            "email": "manager@example.com",
            "username": "manager",
            "password": "Manager123",
            "role": RoleEnum.manager,
        },
        {
            "email": "user@example.com",
            "username": "user",
            "password": "User123",
            "role": RoleEnum.user,
        },
    ]

    created_users = []

    for data in users_data:
        existing = (
            db.query(User)
            .filter(User.email == data["email"])
            .first()
        )

        if existing:
            created_users.append(existing)
            continue

        user = User(
            email=data["email"],
            username=data["username"],
            hashed_password=hash_password(data["password"]),
            role=data["role"],
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        created_users.append(user)

    return created_users


def seed_projects(db, users):
    admin = next(u for u in users if u.role == RoleEnum.admin)
    manager = next(u for u in users if u.role == RoleEnum.manager)
    normal_user = next(u for u in users if u.role == RoleEnum.user)

    projects_data = [
        {
            "title": "Website Redesign",
            "description": "Corporate website modernization",
            "status": StatusEnum.draft,
            "owner_id": admin.id,
        },
        {
            "title": "CRM Migration",
            "description": "Move customer data to new CRM",
            "status": StatusEnum.active,
            "owner_id": manager.id,
        },
        {
            "title": "Mobile Application",
            "description": "Android and iOS development",
            "status": StatusEnum.completed,
            "owner_id": normal_user.id,
        },
        {
            "title": "Analytics Dashboard",
            "description": "Reporting and metrics dashboard",
            "status": StatusEnum.archived,
            "owner_id": manager.id,
        },
        {
            "title": "Customer Portal",
            "description": "Self-service customer platform",
            "status": StatusEnum.active,
            "owner_id": admin.id,
        },
    ]

    for data in projects_data:
        existing = (
            db.query(Project)
            .filter(Project.title == data["title"])
            .first()
        )

        if existing:
            continue

        project = Project(**data)
        db.add(project)

    db.commit()


def run():
    db = SessionLocal()

    try:
        users = seed_users(db)
        seed_projects(db, users)

        print("Seeding completed successfully.")

    except Exception as e:
        print(f"Seeding failed: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    run()