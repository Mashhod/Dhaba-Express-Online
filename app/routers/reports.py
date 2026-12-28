"""GET /reports/sales for staff. (Milestone 7)"""

from collections import Counter

from fastapi import APIRouter
from sqlmodel import select

from app.database import SessionDep
from app.models import Order, OrderItem
from app.schemas import SalesReport
from app.security import StaffUser

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/sales", response_model=SalesReport)
def sales_report(staff: StaffUser, session: SessionDep):
    """How the day went: counts by status, revenue from delivered orders, and the best seller."""
    orders = session.exec(select(Order)).all()
    by_status = Counter(order.status for order in orders)
    revenue = sum(order.total for order in orders if order.status == "delivered")

    sold = session.exec(
        select(OrderItem.dish_name, OrderItem.quantity)
        .join(Order, Order.id == OrderItem.order_id)
        .where(Order.status == "delivered")
    ).all()
    per_dish = Counter()
    for dish_name, quantity in sold:
        per_dish[dish_name] += quantity
    best_seller = per_dish.most_common(1)[0][0] if per_dish else None

    return SalesReport(
        orders=len(orders),
        by_status=dict(sorted(by_status.items())),
        revenue=revenue,
        best_seller=best_seller,
    )