from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from app.database import init_db, engine
from app.models import User
from app.schemas import UserCreate, UserRead, Token, ReportCreate, ReportRead
from app.auth import get_password_hash, verify_password, create_access_token, get_current_user, bearer_scheme
from app.crud import create_user, get_user_by_email, create_report, get_reports_for_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    # создаём админа, если его нет
    with Session(engine) as session:
        admin = session.exec(select(User).where(User.email=="admin@example.com")).first()
        if not admin:
            u = User(email="admin@example.com", hashed_password=get_password_hash("admin123"), role="admin")
            session.add(u)
            session.commit()
    yield
    # Shutdown (если нужно)

app = FastAPI(
    title="Reports API",
    description="API для управления отчётами с аутентификацией",
    version="1.0.0",
    lifespan=lifespan
)

# Настройка безопасности для Swagger UI
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    # Оставляем только одну схему безопасности Bearer
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
    
    # Настраиваем схемы безопасности
    if "securitySchemes" not in openapi_schema.get("components", {}):
        openapi_schema["components"]["securitySchemes"] = {}
    
    schemes = openapi_schema["components"]["securitySchemes"]
    
    # Оставляем HTTPBearer (он автоматически создаётся FastAPI)
    # Добавляем описание для HTTPBearer
    if "HTTPBearer" in schemes:
        schemes["HTTPBearer"]["description"] = "Введите JWT токен, полученный через /auth/login"
    
    # Удаляем OAuth2PasswordBearer, если он есть (он не нужен для защищённых эндпоинтов)
    if "OAuth2PasswordBearer" in schemes:
        del schemes["OAuth2PasswordBearer"]
    
    # Добавляем security для защищённых эндпоинтов
    # Используем HTTPBearer (не переименовываем, чтобы Swagger UI правильно работал)
    for path, path_item in openapi_schema.get("paths", {}).items():
        for method in ["get", "post", "put", "delete", "patch"]:
            if method in path_item:
                operation = path_item[method]
                # Если эндпоинт требует авторизации
                if path in ["/auth/me", "/reports"]:
                    # Используем HTTPBearer (как он называется в FastAPI)
                    operation["security"] = [{"HTTPBearer": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

@app.get("/")
def root():
    return {
        "message": "Добро пожаловать в Reports API",
        "docs": "/docs",
        "endpoints": {
            "register": "POST /auth/register",
            "login": "POST /auth/login",
            "me": "GET /auth/me",
            "create_report": "POST /reports",
            "list_reports": "GET /reports"
        }
    }

@app.post("/auth/register", response_model=UserRead)
def register(user_in: UserCreate):
    existing = get_user_by_email(user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = get_password_hash(user_in.password)
    user = create_user(user_in.email, hashed, role=user_in.role or "staff")
    return UserRead.model_validate(user)

@app.post("/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token = create_access_token({"sub": str(user.id)})
    return Token(access_token=access_token)

@app.get("/auth/me", response_model=UserRead, dependencies=[Depends(bearer_scheme)])
def me(current_user: User = Depends(get_current_user)):
    """
    Получить информацию о текущем пользователе.
    Требует Bearer токен в заголовке Authorization.
    """
    return UserRead.model_validate(current_user)

@app.post("/reports", response_model=ReportRead, dependencies=[Depends(bearer_scheme)])
def create_report_endpoint(report_in: ReportCreate, current_user: User = Depends(get_current_user)):
    """
    Создать новый отчёт.
    Требует Bearer токен в заголовке Authorization.
    """
    if not report_in.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")
    report = create_report(report_in.category, report_in.message, current_user.id)
    return ReportRead.model_validate(report)

@app.get("/reports", response_model=list[ReportRead], dependencies=[Depends(bearer_scheme)])
def list_reports(current_user: User = Depends(get_current_user)):
    """
    Получить список отчётов.
    Admin видит все отчёты, staff - только свои.
    Требует Bearer токен в заголовке Authorization.
    """
    reports = get_reports_for_user(current_user)
    return [ReportRead.model_validate(r) for r in reports]
