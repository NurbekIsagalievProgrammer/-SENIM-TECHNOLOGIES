from sqlmodel import Session, select
from app.models import User, Report
from app.database import engine

def create_user(email: str, hashed_password: str, role: str = "staff") -> User:
    with Session(engine) as session:
        user = User(email=email, hashed_password=hashed_password, role=role)
        session.add(user)
        session.commit()
        session.refresh(user)
        return user

def get_user_by_email(email: str) -> User | None:
    with Session(engine) as session:
        statement = select(User).where(User.email == email)
        return session.exec(statement).first()

def get_user_by_id(user_id: int) -> User | None:
    with Session(engine) as session:
        return session.get(User, user_id)

def create_report(category: str, message: str, user_id: int) -> Report:
    with Session(engine) as session:
        report = Report(category=category, message=message, user_id=user_id)
        session.add(report)
        session.commit()
        session.refresh(report)
        return report

def get_reports_for_user(user: User):
    with Session(engine) as session:
        if user.role == "admin":
            statement = select(Report)
        else:
            statement = select(Report).where(Report.user_id == user.id)
        return session.exec(statement).all()
