# Tasks.md — Step-by-Step Checklist for Dhaba Express Online

## Milestone 1: Setup (test_1_setup.py)

- [x] Implement Settings in config.py (all fields with validation)
- [x] Implement init_db() in database.py (create tables, seed menu, log)
- [x] Implement get_session() generator in database.py
- [x] Implement middleware in main.py (X-Process-Time header, logging)
- [x] Implement dhaba_error_handler in main.py
- [x] Implement GET /health endpoint in main.py
- [x] Verify: `uv run pytest tests/test_1_setup.py -x`

## Milestone 2: Schemas (test_2_schemas.py)

- [x] Implement UserCreate (username pattern, password length, before validator)
- [x] Implement UserPublic (id, username, role, from_attributes)
- [x] Implement Token (access_token, token_type default "bearer")
- [x] Implement DishPublic (id, name, price, spicy, from_attributes)
- [x] Implement MenuFilter (max_price, spicy, search, extra="forbid")
- [x] Implement OrderItemIn (dish_id >=1, quantity 1-20 default 1)
- [x] Implement OrderCreate (items 1-10, address 10-200, note <=200, duplicate dish check)
- [x] Implement OrderItemPublic (dish_id, dish_name, quantity, unit_price, line_total)
- [x] Implement OrderPublic (all fields + computed item_count)
- [x] Implement StatusEvent (order_id, status, delivery_minutes)
- [x] Implement CookStarted (waiting)
- [x] Implement SalesReport (orders, by_status, revenue, best_seller)
- [x] Verify: `uv run pytest tests/test_2_schemas.py -x`

## Milestone 3: Menu (test_3_menu.py)

- [x] Implement GET /menu in routers/menu.py (filters, available only, sorted by name)
- [x] Implement GET /menu/{dish_id} in routers/menu.py (404 if missing/sold out)
- [x] Verify: `uv run pytest tests/test_3_menu.py -x`

## Milestone 4: Auth (test_4_auth.py)

- [x] Implement hash_password, verify_password in security.py
- [x] Implement authenticate in security.py (timing-safe)
- [x] Implement create_access_token in security.py
- [x] Implement get_current_user in security.py
- [x] Implement require_staff in security.py
- [x] Implement ensure_staff_account in security.py
- [x] Implement POST /auth/register in routers/auth.py
- [x] Implement POST /auth/token in routers/auth.py
- [x] Implement GET /auth/me in routers/auth.py
- [x] Verify: `uv run pytest tests/test_4_auth.py -x`

## Milestone 5: Orders (test_5_orders.py)

- [x] Implement get_owned_order dependency in routers/orders.py
- [x] Implement POST /orders in routers/orders.py
- [x] Implement GET /orders in routers/orders.py (filters, pagination, newest first)
- [x] Implement GET /orders/{order_id} in routers/orders.py
- [x] Implement POST /orders/{order_id}/cancel in routers/orders.py
- [x] Verify: `uv run pytest tests/test_5_orders.py -x`

## Milestone 6: Kitchen (test_6_kitchen.py)

- [x] Implement weather_client in services.py
- [x] Implement delivery_minutes in services.py
- [x] Implement take_payment in services.py (with @retry)
- [x] Implement process_order in kitchen.py
- [x] Implement process_all in kitchen.py
- [x] Implement POST /kitchen/cook in routers/kitchen.py
- [x] Verify: `uv run pytest tests/test_6_kitchen.py -x`

## Milestone 7: Live & Reports (test_7_live.py)

- [x] Implement current_status (ready) — verify it works
- [x] Implement GET /orders/{id}/events SSE in routers/orders.py
- [x] Implement GET /reports/sales in routers/reports.py
- [x] Verify: `uv run pytest tests/test_7_live.py -x`

## Final Verification

- [x] Run full suite: `uv run pytest`
- [x] All 67 tests pass
- [x] Manual smoke test: register, order, staff cook, watch live status
- [x] No test files modified

## Frontend UI Polish (post-backend)

- [ ] Verify responsive layout on mobile/tablet/desktop
- [ ] Add smooth card entrance animations
- [ ] Add button micro-interactions
- [ ] Add animated order progress bar
- [ ] Add live stove cooking indicators
- [ ] Add toast notifications
- [ ] Test with prefers-reduced-motion