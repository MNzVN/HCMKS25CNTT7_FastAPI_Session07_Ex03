from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0},
]

orders_db = []


class OrderCreate(BaseModel):
    product_id: int
    quantity: int


class APIResponse(BaseModel):
    statusCode: int
    message: str
    data: dict | None = None


def find_product(product_id: int):
    return next(
        (product for product in products_db if product["id"] == product_id), None
    )


@app.post("/orders", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate):
    product = find_product(order.product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Sản phẩm không tồn tại"
        )

    if order.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0",
        )

    if order.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho",
        )

    product["stock"] -= order.quantity

    new_order = {
        "id": len(orders_db) + 1,
        "product_id": product["id"],
        "product_name": product["name"],
        "quantity": order.quantity,
        "price": product["price"],
        "total": product["price"] * order.quantity,
    }

    orders_db.append(new_order)

    return APIResponse(
        statusCode=status.HTTP_201_CREATED,
        message="Tạo đơn hàng thành công",
        data=new_order,
    )
