# Spec: Dhaba Express Online

- Feature: Dhaba Express Online
- Status: Draft

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal

A web service that turns a restaurant into an online ordering system. Customers register, log in, see the menu, order several dishes, and cancel. Staff start the kitchen: payment, two stoves, delivery time from live weather. Customers watch their order change live on a web page. Staff see a sales report.

## 2. User stories

- As a customer, I want to register with a username and password, so that I can place orders.
- As a customer, I want to log in, so that I receive a token to access protected features.
- As a customer, I want to browse available dishes sorted by name, so that I can choose what to order.
- As a customer, I want to filter dishes by price, spicy flag, or name search, so that I can find what I want.
- As a customer, I want to place an order for multiple dishes with quantities, so that I can get food delivered.
- As a customer, I want to cancel my order while it is still placed, so that I can change my mind.
- As a customer, I want to watch my order status change in real time, so that I know when it will arrive.
- As staff, I want to start the kitchen to process all placed orders, so that orders move forward.
- As staff, I want each order charged through a payment company, so that revenue is collected.
- As staff, I want orders to cook on a limited number of stoves, so that resources are managed.
- As staff, I want delivery time based on live weather, so that estimates are accurate.
- As staff, I want a sales report, so that I can see business performance.

## 3. Rules

### Setup & Ops
- R1: Health endpoint returns status ok and the app name.
- R2: Middleware adds a process-time header and logs each request.
- R3: Errors produce a JSON response with a detail message.
- R4: Staff account is ensured at startup.
- R5: Non-staff users cannot access kitchen or report endpoints.

### Auth & Security
- R6: Username is 3 to 20 characters, only lowercase letters, numbers, and underscores; trimmed and lowercased before validation.
- R7: Password is 8 to 64 characters.
- R8: Login returns a signed token that expires after a configurable time.
- R9: Wrong username and wrong password produce the same error.

### Menu
- R10: Available dishes are shown sorted by name; sold-out dishes are hidden.
- R11: Dishes can be filtered by maximum price, spicy flag, or name search; unrecognized query parameters are rejected.

### Orders & Ownership
- R12: An order contains 1 to 10 different dishes; each quantity 1 to 20; no duplicate dish; price comes from the database; unknown or sold-out dishes are rejected.
- R13: Address is required, 10 to 200 characters; optional note up to 200 characters.
- R14: Cancel only placed orders; non-placed orders rejected with conflict; atomic check prevents race with kitchen claiming.
- R15: Customers see only their own orders; accessing another customer's order returns not-found; staff see all orders.

### Kitchen & Payment
- R16: Staff triggers cooking for all placed orders; orders claimed atomically with no double-processing; processing runs in the background; response returns the count of orders waiting (zero if none).
- R17: Each order is charged through a payment company; timeout per attempt; 3 attempts total; connection errors trigger retry; all failures result in failed status; a failed payment stops only that order.
- R18: Kitchen has a configurable number of stoves; at most that many orders cook simultaneously; orders wait their turn; cooking takes a configurable number of seconds.

### Weather
- R19: Delivery time from live weather: rain yields 50 minutes, no rain yields 30 minutes; any API error yields 30 minutes; rain field is used; one weather check per batch.

### Live Updates & Reports
- R20: Customer watches order status change live via a stream that ends on a final status; only the owner may watch, others get not-found.
- R21: Sales report shows total orders, orders grouped by status sorted by status name, revenue as sum of delivered order totals, best seller as the dish with highest quantity in delivered orders (null if none).
- R22: Report still shows order count and zero revenue when no delivered orders; best seller null when no delivered orders.

## 4. Acceptance criteria

### Setup & Ops
- R1-a: Given no auth, when requesting health, then status ok and app name returned.
- R2-a: Given any request, when processed, then a process-time header is added and the request is logged.
- R3-a: Given an application error, when returned, then a JSON response with a detail message.
- R4-a: Given app startup completes, when checked, then a staff user exists in the database.
- R5-a: Given a non-staff token, when accessing kitchen or report endpoints, then rejected.

### Auth & Security
- R6-a: Given a username with 2 characters, when registering, then rejected.
- R6-b: Given a username with uppercase letters, when registering, then rejected.
- R6-c: Given a username with spaces, when registering, then rejected.
- R6-d: Given username "  John_Doe  ", when registering, then stored as "john_doe".
- R7-a: Given a password with 7 characters, when registering, then rejected.
- R7-b: Given a password with 65 characters, when registering, then rejected.
- R8-a: Given valid credentials, when logging in, then a token is returned with an expiry time.
- R9-a: Given a wrong username, when logging in, then the same error as a wrong password.

### Menu
- R10-a: Given 5 dishes with 2 sold out, when browsing menu, then 3 available dishes shown sorted by name.
- R11-a: Given max_price=100, when browsing, then only dishes priced 100 or less shown.
- R11-b: Given spicy=true, when browsing, then only spicy dishes shown.
- R11-c: Given search="curry", when browsing, then only dishes with "curry" in the name shown.
- R11-d: Given an unrecognized query parameter, when browsing, then rejected.

### Orders & Ownership
- R12-a: Given 0 items, when placing order, then rejected.
- R12-b: Given 11 items, when placing order, then rejected.
- R12-c: Given quantity 0, when placing order, then rejected.
- R12-d: Given quantity 21, when placing order, then rejected.
- R12-e: Given duplicate dish_id in items, when placing order, then rejected with "only once".
- R12-f: Given unknown dish_id, when placing order, then rejected.
- R12-g: Given sold-out dish_id, when placing order, then rejected.
- R12-h: Given client sends a price, when placing order, then the database price is used.
- R13-a: Given address with 9 characters, when placing order, then rejected.
- R13-b: Given address with 201 characters, when placing order, then rejected.
- R13-c: Given note with 201 characters, when placing order, then rejected.
- R14-a: Given an order in placed status, when cancelling, then status becomes cancelled.
- R14-b: Given an order in paid status, when cancelling, then rejected with conflict.
- R14-c: Given an order already cancelled, when cancelling again, then rejected with conflict.
- R15-a: Given customer A's order, when customer B lists orders, then A's order not shown.
- R15-b: Given customer B's order, when customer A reads it, then not-found returned.

### Kitchen & Payment
- R16-a: Given 3 placed orders, when staff cooks, then all 3 claimed and processed in the background.
- R16-b: Given 2 simultaneous cook requests, when processed, then no double-processing.
- R16-c: Given 3 placed orders, when staff cooks, then response shows 3 orders waiting.
- R16-d: Given no placed orders, when kitchen starts, then waiting count is 0.
- R17-a: Given an order reaches payment, when processing, then charged through the payment company.
- R17-b: Given a payment beyond its time limit, when processing, then the attempt times out.
- R17-c: Given payment fails twice then succeeds, when processing, then 3 attempts made and order delivered.
- R17-d: Given payment fails all 3 times, when processing, then order status becomes failed.
- R17-e: Given one order payment fails, when processing, then other orders still delivered.
- R17-f: Given payment timeout, when processing, then retry attempted.
- R17-g: Given connection error, when processing, then retry attempted.
- R18-a: Given 2 stoves configured, when cooking, then at most 2 orders cook at once.
- R18-b: Given 4 orders and 2 stoves, when cooking, then no more than 2 cook simultaneously.
- R18-c: Given 3 orders and 1 stove, when cooking, then the third waits for the stove.
- R18-d: Given cook seconds=2, when cooking, then each order cooks for 2 seconds.
- R18-e: Given 3 stoves configured, when cooking, then at most 3 simultaneous.

### Weather
- R19-a: Given rain=5, when processing, then delivery time is 50 minutes.
- R19-b: Given rain=0, when processing, then delivery time is 30 minutes.
- R19-c: Given weather API error, when processing, then delivery time defaults to 30 minutes.
- R19-d: Given 5 orders, when processing, then weather is checked once for the batch.
- R19-e: Given HTTP error from weather API, when processing, then delivery time defaults to 30 minutes.
- R19-f: Given malformed weather data, when processing, then delivery time defaults to 30 minutes.

### Live Updates & Reports
- R20-a: Given a valid order, when connecting to the event stream, then status updates received.
- R20-b: Given an order reaches delivered, when streaming, then the stream ends.
- R20-c: Given another user's order, when watching the event stream, then not-found returned.
- R20-d: Given a non-existent order, when watching events, then not-found returned.
- R21-a: Given 3 delivered orders totaling 500, when report requested, then revenue is 500.
- R21-b: Given delivered orders with dish quantities 5 and 3, when report requested, then best seller is the dish with quantity 5.
- R21-c: Given no delivered orders, when report requested, then best seller is null.
- R22-a: Given no delivered orders, when report requested, then orders count still shown and revenue 0.

## 5. Edge cases

- Empty menu returns an empty list.
- Duplicate username registration returns an error.
- Missing or invalid token returns not-authenticated.
- Non-staff accessing staff-only endpoints returns forbidden.
- Cancelling an already cancelled order returns conflict.
- Watching a non-existent order returns not-found.
- Weather API returning malformed data defaults to 30 minutes.
- Payment timeout triggers retry.
- Connection error triggers retry.
- Best seller is null when there are no delivered orders.
- Sales report shows zero revenue when no delivered orders exist.

## 6. Not included

- No real payment processing; a pretend payment company is used.
- No real delivery tracking; delivery_minutes is an estimate only.
- No user profile editing.
- No dish management endpoints; dishes are seeded at startup.
- No order modification after placement.
- No multi-restaurant support.
- No email or SMS notifications.

## 7. Change log

- v1 (2026-12-28): first version, consolidated 58 rules into 22 domain-grouped rules.

### Old-to-new ID mapping

| Old ID | New ID | Old ID | New ID |
|---|---|---|---|
| R1 | R6 | R30 | R18 |
| R2 | R7 | R31 | R18 |
| R3 | R6 | R32 | R18 |
| R4 | R8 | R33 | R19 |
| R5 | R9 | R34 | R19 |
| R6 | R10 | R35 | R19 |
| R7 | R11 | R36 | R19 |
| R8 | R11 | R37 | R19 |
| R9 | R12 | R38 | R21 |
| R10 | R12 | R39 | R21 |
| R11 | R12 | R40 | R21 |
| R12 | R13 | R41 | R21 |
| R13 | R13 | R42 | R22 |
| R14 | R12 | R43 | R15 |
| R15 | R12 | R44 | R15 |
| R16 | R14 | R45 | R15 |
| R17 | R14 | R46 | R16 |
| R18 | R20 | R47 | R18 |
| R19 | R20 | R48 | R19 |
| R20 | R20 | R49 | R19 |
| R21 | R16 | R50 | R17 |
| R22 | R16 | R51 | R17 |
| R23 | R16 | R52 | R17 |
| R24 | R17 | R53 | R17 |
| R25 | R17 | R54 | R1 |
| R26 | R17 | R55 | R2 |
| R27 | R17 | R56 | R3 |
| R28 | R17 | R57 | R4 |
| R29 | R18 | R58 | R5 |