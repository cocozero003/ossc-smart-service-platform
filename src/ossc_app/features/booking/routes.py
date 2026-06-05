import os
from datetime import datetime, timedelta

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from ossc_app.core.config import BASE_DIR
from ossc_app.db.database import get_db
from ossc_app.features.auth.routes import get_current_user
from ossc_app.features.booking.services import create_qr, generate_available_slots, generate_booking_code

router = APIRouter()
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def require_login(request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            detail="Redirect",
            headers={"Location": "/login"},
        )
    return user


@router.get("/book", response_class=HTMLResponse)
async def book_get(request: Request):
    require_login(request)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM service_categories")
    categories = cur.fetchall()
    cur.execute("SELECT * FROM service_types")
    service_types = cur.fetchall()
    conn.close()
    return templates.TemplateResponse(
        "book.html",
        {"request": request, "categories": categories, "types": service_types},
    )


@router.post("/screening", response_class=HTMLResponse)
async def screening(request: Request, category_id: int = Form(...), type_id: int = Form(...)):
    require_login(request)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM service_categories WHERE id = ?", (category_id,))
    category = cur.fetchone()
    cur.execute("SELECT * FROM service_types WHERE id = ?", (type_id,))
    service_type = cur.fetchone()
    conn.close()

    return templates.TemplateResponse(
        "screening.html",
        {
            "request": request,
            "category": category,
            "service_type": service_type,
            "category_id": category_id,
            "type_id": type_id,
        },
    )


@router.post("/slots", response_class=HTMLResponse)
async def slots(
    request: Request,
    category_id: int = Form(...),
    type_id: int = Form(...),
    channel: str = Form(...),
    issue: str = Form(...),
):
    require_login(request)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT estimated_duration FROM service_types WHERE id = ?", (type_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=400, detail="Invalid service type")

    duration = row["estimated_duration"]
    today = datetime.now().date()
    available_slots = {}
    for offset in range(7):
        date_str = (today + timedelta(days=offset)).isoformat()
        available_slots[date_str] = generate_available_slots(date_str, duration)

    return templates.TemplateResponse(
        "slots.html",
        {
            "request": request,
            "category_id": category_id,
            "type_id": type_id,
            "channel": channel,
            "issue": issue,
            "available_slots": available_slots,
        },
    )


@router.post("/confirm", response_class=HTMLResponse)
async def confirm(
    request: Request,
    category_id: int = Form(...),
    type_id: int = Form(...),
    channel: str = Form(...),
    issue: str = Form(...),
    date: str = Form(...),
    time: str = Form(...),
):
    user = require_login(request)
    try:
        start_time, end_time = time.split("|")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid time format") from exc

    booking_code = generate_booking_code()
    created_at = datetime.now().isoformat()
    screening_response = f"Issue: {issue}; Channel: {channel}"

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO appointments
        (user_id, category_id, type_id, date, start_time, end_time, channel, notes, booking_code, screening_response, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user["id"],
            category_id,
            type_id,
            date,
            start_time,
            end_time,
            channel,
            issue,
            booking_code,
            screening_response,
            created_at,
        ),
    )
    conn.commit()
    conn.close()

    img_path = create_qr(booking_code)

    return templates.TemplateResponse(
        "confirm.html",
        {
            "request": request,
            "booking_code": booking_code,
            "date": date,
            "start_time": start_time,
            "end_time": end_time,
            "channel": channel,
            "issue": issue,
            "qr_path": "/static/qr/" + os.path.basename(img_path),
        },
    )


@router.get("/appointments", response_class=HTMLResponse)
async def my_appointments(request: Request):
    user = require_login(request)
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT a.*, c.name AS category_name, t.name AS type_name
        FROM appointments a
        JOIN service_categories c ON a.category_id = c.id
        JOIN service_types t ON a.type_id = t.id
        WHERE a.user_id = ?
        ORDER BY date DESC, start_time DESC
        """,
        (user["id"],),
    )
    appointments = cur.fetchall()
    conn.close()

    return templates.TemplateResponse(
        "appointments.html",
        {"request": request, "appointments": appointments},
    )
