"""GET /menu and GET /menu/{dish_id}. (Milestone 3)
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query
from sqlmodel import col, select

from app.database import SessionDep
from app.models import Dish
from app.schemas import DishPublic, MenuFilter

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("", response_model=list[DishPublic])
def read_menu(filters: Annotated[MenuFilter, Query()], session: SessionDep) -> list[DishPublic]:
    query = select(Dish).where(Dish.available == True)
    if filters.max_price is not None:
        query = query.where(Dish.price <= filters.max_price)
    if filters.spicy is not None:
        query = query.where(Dish.spicy == filters.spicy)
    if filters.search is not None:
        query = query.where(col(Dish.name).icontains(filters.search))
    query = query.order_by(Dish.name)
    return [DishPublic.model_validate(d) for d in session.exec(query).all()]


@router.get("/{dish_id}", response_model=DishPublic)
def read_dish(dish_id: Annotated[int, Path(ge=1)], session: SessionDep) -> DishPublic:
    dish = session.get(Dish, dish_id)
    if dish is None or not dish.available:
        raise HTTPException(status_code=404, detail="Dish not found")
    return DishPublic.model_validate(dish)
