# Plan.md — Full Technical Plan for Dhaba Express Online

## 1. Architecture

- Frontend: Static HTML/CSS/JS in `app/static` (index.html, app.js, style.css)
- Backend: FastAPI REST API
- Database: SQLite via SQLModel
- Auth: JWT (HS256) + Argon2 password hashing
- Live updates: Server-Sent Events (SSE)
- Background tasks: asyncio TaskGroup with semaphore for stove concurrency

## 2. Folder Structure

```
app/
  main.py          # App factory, middleware, error handler, health
  config.py        # pydantic-settings
  database.py      # Engine, session, init_db
  models.py        # SQLModel tables (ready)
  schemas.py       # Pydantic schemas
  security.py      # Passwords, JWT, auth deps
  services.py      # Weather client, delivery_minutes, take_payment
  kitchen.py       # process_order, process_all, claim_waiting_orders
  errors.py        # DhabaError hierarchy (ready)
  logs.py          # Logging setup (ready)
  retry.py         # @retry decorator (ready)
  payment_company.py # Pretend payment (ready)
  routers/
    menu.py        # GET /menu, GET /menu/{id}
    auth.py        # register, token, me
    orders.py      # CRUD + cancel + SSE events
    kitchen.py     # POST /kitchen/cook
    reports.py     # GET /reports/sales
  static/
    index.html     # Web page (ready)
    app.js         # Frontend logic (ready)
    style.css      # Styles (ready)
tests/             # 67 ready tests (do not modify)
```

## 3. SQLModel Schemas

### User (table)
- id: int | None = primary_key
- username: str (unique, indexed)
- password_hash: str
- role: str = "customer"
- created_at: datetime

### Dish (table)
- id: int | None = primary_key
- name: str (unique)
- price: int
- spicy: bool = False
- available: bool = True

### Order (table)
- id: int | None = primary_key
- user_id: int (FK user.id)
- status: str = "placed"
- total: int = 0
- address: str
- note: str | None = None
- delivery_minutes: int | None = None
- created_at: datetime
- items: list[OrderItem] (relationship)

### OrderItem (table)
- id: int | None = primary_key
- order_id: int (FK order.id)
- dish_id: int (FK dish.id)
- dish_name: str
- quantity: int
- unit_price: int
- line_total: int

## 4. API Endpoints

| Method | Path | Auth | Response |
|---|---|---|---|
| GET | /health | none | {"status":"ok","app":str} |
| GET | /menu | none | list[DishPublic] |
| GET | /menu/{dish_id} | none | DishPublic |
| POST | /auth/register | none | UserPublic (201) |
| POST | /auth/token | none | Token |
| GET | /auth/me | Bearer | UserPublic |
| POST | /orders | Bearer | OrderPublic (201) |
| GET | /orders | Bearer | list[OrderPublic] |
| GET | /orders/{order_id} | Bearer | OrderPublic |
| POST | /orders/{order_id}/cancel | Bearer | OrderPublic |
| GET | /orders/{order_id}/events | Bearer | SSE stream |
| POST | /kitchen/cook | Staff | CookStarted (202) |
| GET | /reports/sales | Staff | SalesReport |

## 5. Auth & RBAC

- OAuth2PasswordBearer(tokenUrl="/auth/token")
- JWT payload: {"sub": username, "exp": expiry}
- get_current_user: decode JWT, fetch user, 401 on failure
- require_staff: 403 if role != "staff"

## 6. Live Update Mechanism

- SSE via FastAPI EventSourceResponse
- Poll DB every POLL_SECONDS (default 0.5s)
- Yield ServerSentEvent on status change
- Terminate when status in FINAL_STATUSES
- Max duration: EVENTS_MAX_SECONDS (default 300s)

## 7. Frontend UI Design Plan

### Visual System
- Clean typography (system-ui stack)
- Card-based menu layout
- Status progress stepper for orders
- Color palette: teal/ink/saffron/chilli (from style.css)

### Responsive Breakpoints
- Mobile: < 640px (single column)
- Tablet: 640-1024px (2 columns)
- Desktop: > 1024px (3+ columns)

### Animations
- Page/card entrance transitions (fade + slide)
- Button micro-interactions (hover scale, press feedback)
- Animated order progress bar (status transitions)
- Live stove cooking indicators (pulsing animation)
- Toast notifications (slide-in from top)

### CSS Approach
- CSS custom properties for theming
- Flexbox/Grid for layout
- CSS transitions (not JS animations) for performance
- prefers-reduced-motion respect

## 8. Milestone Order

1. Settings, database, middleware, error handler, /health
2. Pydantic schemas
3. Menu endpoints
4. Auth endpoints
5. Order endpoints
6. Kitchen, payment, weather
7. SSE live status, sales report

## 9. Implementation Details

### Milestone 1: config.py
- Add all TODO settings with Field validation:
  - secret_key: str (min_length=32, no default)
  - algorithm: str = "HS256"
  - token_minutes: int = 30, ge=1, le=1440
  - staff_username: str = "owner"
  - staff_password: str (min_length=8, no default)
  - stoves: int = 2, ge=1, le=10
  - cook_seconds: float = 2, ge=0
  - payment_timeout: float = 2, gt=0
  - payment_fail_rate: float = 0.2, ge=0, le=1
  - payment_max_delay: float = 3, ge=0
  - weather_url: str = "https://api.open-meteo.com/v1/forecast"
  - city_lat: float = 24.86
  - city_lon: float = 67.01
  - poll_seconds: float = 0.5, gt=0
  - events_max_seconds: float = 300, gt=0

### Milestone 1: database.py
- init_db(): Create folder, create_tables, seed MENU dishes, commit, log info
- get_session(): async generator with Session(engine), yield, close

### Milestone 1: main.py
- add_process_time: middleware with X-Process-Time header and logging
- dhaba_error_handler: exception handler for DhabaError → JSONResponse
- GET /health endpoint returning {"status":"ok","app":settings.app_name}

### Milestone 2: schemas.py
- UserCreate: username with pattern, password length, before_validator trim+lowercase
- UserPublic: id, username, role, from_attributes
- Token: access_token, token_type="bearer"
- DishPublic: id, name, price, spicy, from_attributes
- MenuFilter: max_price, spicy, search, extra="forbid"
- OrderItemIn: dish_id ge=1, quantity 1-20
- OrderCreate: items 1-10, address validation, note <=200, duplicate dish check
- OrderItemPublic, OrderPublic, StatusEvent, CookStarted, SalesReport