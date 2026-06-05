from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from ossc_app.core.config import BASE_DIR
from ossc_app.db.database import get_db
from ossc_app.features.auth.routes import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("dashboard.html", {"request": request, "user": user})


@router.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")
    if user["is_admin"] != 1:
        raise HTTPException(status_code=403, detail="Access denied")

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT a.*, u.full_name AS user_name, c.name AS category_name, t.name AS type_name
        FROM appointments a
        JOIN users u ON a.user_id = u.id
        JOIN service_categories c ON a.category_id = c.id
        JOIN service_types t ON a.type_id = t.id
        ORDER BY date DESC, start_time DESC
        """
    )
    appointments = cur.fetchall()
    conn.close()

    return templates.TemplateResponse(
        "admin_dashboard.html",
        {"request": request, "appointments": appointments},
    )
