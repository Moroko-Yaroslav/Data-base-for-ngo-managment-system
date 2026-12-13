from contextlib import asynccontextmanager
from datetime import date
from fastapi import Request
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Project, Veteran, Member, Assistance, Permission, ProjectMember, ProjectVeteran, MemberPermission
from . import crud
from .auth import hash_password, verify_password, make_session, current_member, require_user, require_editor, require_admin
from .schemas import ProjectIn, VeteranIn, AssistanceIn, PermissionIn
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import JSONResponse

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with next(get_db()) as db:
        if not db.scalar(select(Member).where(Member.login == "admin")):
            db.add(Member(first_name="Системний", last_name="Адміністратор", position="Адміністратор", login="admin", password_hash=hash_password("Admin123!"), role="admin"))
            db.commit()
        if not db.scalar(select(Permission)):
            db.add_all([
                Permission(permission_name="manage_projects", description="Створення та редагування проєктів"),
                Permission(permission_name="manage_veterans", description="Облік ветеранів"),
                Permission(permission_name="view_reports", description="Перегляд звітів"),
            ])
            db.commit()
    yield

app = FastAPI(
    title="ГО БЛОКПОСТ — інформаційна система",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

def page(request, db, template, **context):
    return templates.TemplateResponse(template, {"request": request, "user": current_member(request, db), **context})

@app.get("/docs", include_in_schema=False)
def admin_docs(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)

    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Документація REST API"
    )


@app.get("/openapi.json", include_in_schema=False)
def admin_openapi(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)

    return JSONResponse(app.openapi())

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    return HTMLResponse("<h2>Операцію не виконано</h2><p>Перевірте унікальність значень і зв’язки між записами.</p><a href='/'>На головну</a>", status_code=409)

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    return page(request, db, "index.html", stats=crud.dashboard_stats(db), projects=crud.list_projects(db)[:5])

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db)):
    return page(request, db, "login.html", error=None)

@app.post("/login")
def login(request: Request, login: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    member = db.scalar(select(Member).where(Member.login == login))
    if not member or not verify_password(password, member.password_hash):
        return page(request, db, "login.html", error="Неправильний логін або пароль")
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("ngo_session", make_session(member), httponly=True, samesite="lax", max_age=43200, secure=False)
    return response

@app.post("/logout")
def logout():
    response = RedirectResponse("/", status_code=303); response.delete_cookie("ngo_session"); return response

@app.get("/projects", response_class=HTMLResponse)
def projects_page(request: Request, db: Session = Depends(get_db)):
    return page(
        request,
        db,
        "projects.html",
        projects=crud.list_projects(db)
    )


@app.get("/projects/{item_id}", response_class=HTMLResponse)
def project_details(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    require_user(request, db)

    project = db.get(Project, item_id)

    if not project:
        raise HTTPException(404, "Проєкт не знайдено")

    records = crud.list_project_assistance(db, item_id)

    return page(
        request,
        db,
        "project_details.html",
        project=project,
        records=records
    )


@app.post("/projects")
def add_project(
    request: Request,
    project_name: str = Form(...),
    description: str = Form(""),
    start_date: str = Form(""),
    end_date: str = Form(""),
    status: str = Form("planned"),
    budget: str = Form(""),
    db: Session = Depends(get_db)
):
    require_admin(request, db)

    data = ProjectIn(
        project_name=project_name,
        description=description or None,
        start_date=date.fromisoformat(start_date) if start_date else None,
        end_date=date.fromisoformat(end_date) if end_date else None,
        status=status,
        budget=budget or None
    )

    crud.create_project(db, data.model_dump())

    return RedirectResponse("/projects", status_code=303)


@app.post("/projects/{item_id}/delete")
def remove_project(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    require_admin(request, db)

    obj = db.get(Project, item_id)

    if obj:
        crud.delete_project(db, obj)

    return RedirectResponse("/projects", status_code=303)

@app.get("/veterans", response_class=HTMLResponse)
def veterans_page(
    request: Request,
    db: Session = Depends(get_db)
):
    require_user(request, db)

    return page(
        request,
        db,
        "veterans.html",
        veterans=crud.list_veterans(db)
    )


@app.post("/veterans")
def add_veteran(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    middle_name: str = Form(""),
    phone: str = Form(""),
    contact_info: str = Form(""),
    veteran_status: str = Form("registered"),
    db: Session = Depends(get_db)
):
    require_editor(request, db)

    data = VeteranIn(
        first_name=first_name,
        last_name=last_name,
        middle_name=middle_name or None,
        phone=phone or None,
        contact_info=contact_info or None,
        veteran_status=veteran_status
    )

    crud.create_veteran(db, data.model_dump())

    return RedirectResponse("/veterans", status_code=303)


@app.post("/veterans/{item_id}/delete")
def remove_veteran(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    require_admin(request, db)

    obj = db.get(Veteran, item_id)

    if obj:
        crud.delete_veteran(db, obj)

    return RedirectResponse("/veterans", status_code=303)

@app.get("/assistance", response_class=HTMLResponse)
def assistance_page(
    request: Request,
    db: Session = Depends(get_db)
):
    user = current_member(request, db)

    return page(
        request,
        db,
        "assistance.html",
        user=user,
        records=crud.list_assistance(db),
        projects=crud.list_projects(db),
        veterans=crud.list_veterans(db)
    )



@app.post("/assistance")
def add_assistance(
    request: Request,
    project_id: int = Form(...),
    veteran_id: int = Form(...),
    assistance_type: str = Form(...),
    description: str = Form(""),
    amount: str = Form(""),
    status: str = Form("provided"),
    db: Session = Depends(get_db)
):
    user = require_editor(request, db)

    project = db.get(Project, project_id)
    veteran = db.get(Veteran, veteran_id)

    if not project or not veteran:
        raise HTTPException(404, "Проєкт або ветеран не знайдений")

    link = db.scalar(
        select(ProjectVeteran).where(
            ProjectVeteran.project_id == project_id,
            ProjectVeteran.veteran_id == veteran_id
        )
    )

    if not link:
        db.add(
            ProjectVeteran(
                project_id=project_id,
                veteran_id=veteran_id
            )
        )
        db.flush()

    data = AssistanceIn(
        project_id=project_id,
        veteran_id=veteran_id,
        assistance_type=assistance_type,
        description=description or None,
        amount=amount or None,
        status=status
    )

    assistance_data = data.model_dump()
    assistance_data["provider_id"] = user.member_id

    crud.create_assistance(db, assistance_data)

    return RedirectResponse("/assistance", status_code=303)


@app.get("/members", response_class=HTMLResponse)
def members_page(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)

    return page(
        request,
        db,
        "members.html",
        members=crud.list_members(db)
    )


@app.post("/members")
def add_member(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    position: str = Form(""),
    login: str = Form(...),
    password: str = Form(...),
    role: str = Form("viewer"),
    db: Session = Depends(get_db)
):
    require_admin(request, db)

    if len(password) < 8:
        raise HTTPException(
            status_code=422,
            detail="Пароль повинен містити щонайменше 8 символів"
        )

    if role not in ["admin", "editor", "viewer"]:
        raise HTTPException(
            status_code=422,
            detail="Неправильно вказана роль"
        )

    crud.create_member(
        db,
        {
            "first_name": first_name,
            "last_name": last_name,
            "position": position or None,
            "login": login,
            "password": password,
            "role": role
        }
    )

    return RedirectResponse("/members", status_code=303)
@app.post("/members/{item_id}/delete")
def remove_member(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    require_admin(request, db)

    member = db.get(Member, item_id)

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Працівника не знайдено"
        )

    # Не дозволяємо адміністратору видалити власний акаунт.
    current_user = current_member(request, db)

    if current_user and current_user.member_id == item_id:
        raise HTTPException(
            status_code=400,
            detail="Не можна видалити власний обліковий запис"
        )

    # Зберігаємо записи допомоги, але прибираємо посилання на працівника.
    assistance_records = db.scalars(
        select(Assistance).where(
            Assistance.provider_id == item_id
        )
    ).all()

    for record in assistance_records:
        record.provider_id = None

    db.delete(member)
    db.commit()

    return RedirectResponse("/members", status_code=303)


@app.get("/permissions", response_class=HTMLResponse)
def permissions_page(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)
    perms = db.scalars(select(Permission).order_by(Permission.permission_id)).all()
    return page(request, db, "permissions.html", permissions=perms)
@app.post("/permissions")
def add_permission(request: Request, permission_name: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    require_admin(request, db); crud.create_permission(db, dict(permission_name=permission_name, description=description or None))
    return RedirectResponse("/permissions", status_code=303)

# REST API: JSON CRUD endpoints for integration and demonstration in Swagger.
@app.post("/api/projects")
def api_create_project(
    data: ProjectIn,
    request: Request,
    db: Session = Depends(get_db)
):
    require_admin(request, db)
    return crud.create_project(db, data)


@app.put("/api/projects/{item_id}")
def api_update_project(
    item_id: int,
    payload: ProjectIn,
    request: Request,
    db: Session = Depends(get_db)
):
    require_admin(request, db)

    obj = db.get(Project, item_id)

    if not obj:
        raise HTTPException(404, "Проєкт не знайдено")

    return crud.update_project(db, obj, payload.model_dump())
    return crud.update_project(db, obj, payload.model_dump())
@app.delete("/api/projects/{item_id}", status_code=204)
def api_delete_project(item_id: int, request: Request, db: Session = Depends(get_db)):
    require_admin(request, db); obj = db.get(Project, item_id)
    if not obj: raise HTTPException(404, "Проєкт не знайдено")
    crud.delete_project(db, obj); return None
@app.get("/api/veterans")
def api_veterans(
    request: Request,
    db: Session = Depends(get_db)
):
    user = require_user(request, db)

    veterans = crud.list_veterans(db)

    if user.role == "viewer":
        return [
            {
                "veteran_id": v.veteran_id,
                "first_name": v.first_name,
                "last_name": v.last_name,
                "middle_name": v.middle_name,
                "veteran_status": v.veteran_status
            }
            for v in veterans
        ]

    return veterans
@app.post("/api/veterans", status_code=201)
def api_create_veteran(payload: VeteranIn, request: Request, db: Session = Depends(get_db)):
    require_editor(request, db); return crud.create_veteran(db, payload.model_dump())
@app.get("/api/assistance")
def api_assistance(
    request: Request,
    db: Session = Depends(get_db)
):
    require_user(request, db)
    return crud.list_assistance(db)
@app.post("/api/assistance", status_code=201)
def api_create_assistance(payload: AssistanceIn, request: Request, db: Session = Depends(get_db)):
    require_editor(request, db)
    link = db.scalar(select(ProjectVeteran).where(ProjectVeteran.project_id == payload.project_id, ProjectVeteran.veteran_id == payload.veteran_id))
    if not link:
        db.add(ProjectVeteran(project_id=payload.project_id, veteran_id=payload.veteran_id))
        db.flush()
    return crud.create_assistance(db, payload.model_dump())
@app.get("/docs", include_in_schema=False)
def admin_docs(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)

    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="API Documentation"
    )


@app.get("/openapi.json", include_in_schema=False)
def admin_openapi(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)

    return app.openapi()


@app.get("/redoc", include_in_schema=False)
def admin_redoc(request: Request, db: Session = Depends(get_db)):
    require_admin(request, db)

    return get_redoc_html(
        openapi_url="/openapi.json",
        title="API Documentation"
    )