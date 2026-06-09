from fastapi import APIRouter, HTTPException, Query
from pydantic import ValidationError

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


async def get_product_or_404(product_id: str) -> Product:
    try:
        product = await Product.get(product_id)
    except (ValidationError, ValueError):
        raise HTTPException(status_code=404, detail="Product not found")
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/", status_code=201)
async def create_product(data: ProductCreate):
    existing = await Product.find_one(Product.sku == data.sku)
    if existing:
        raise HTTPException(status_code=400, detail="SKU already exists")
    product = Product(**data.model_dump())
    await product.insert()
    return product


@router.get("/metrics/summary")
async def get_metrics():
    products = await Product.find_all().to_list()
    total = len(products)
    valuation = sum(p.price * p.stock for p in products)
    out_of_stock = sum(1 for p in products if p.stock == 0)
    return {
        "total_products": total,
        "total_valuation": valuation,
        "out_of_stock_count": out_of_stock,
    }


@router.get("/")
async def get_products(
    search: str = Query(default=None),
    category: str = Query(default=None),
):
    query = {}
    if category:
        query["category"] = category
    products = await Product.find(query).to_list()
    if search:
        search = search.lower()
        products = [
            p for p in products if search in p.name.lower() or search in p.sku.lower()
        ]
    return products


@router.get("/{product_id}")
async def get_product(product_id: str):
    return await get_product_or_404(product_id)


@router.put("/{product_id}")
async def update_product(product_id: str, data: ProductUpdate):
    product = await get_product_or_404(product_id)
    update_data = data.model_dump(exclude_none=True)
    await product.set(update_data)
    return product


@router.patch("/{product_id}/restock")
async def restock_product(product_id: str):
    product = await get_product_or_404(product_id)
    await product.set({"stock": product.stock + 10})
    return product


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: str):
    product = await get_product_or_404(product_id)
    await product.delete()
