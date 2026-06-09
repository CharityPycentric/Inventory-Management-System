import httpx
import pandas as pd
import streamlit as st

API_URL = "http://127.0.0.1:8000"


def api_get(path: str, params: dict | None = None):
    with httpx.Client(timeout=10.0) as client:
        r = client.get(f"{API_URL}{path}", params=params)
        r.raise_for_status()
        return r.json()


def api_post(path: str, data: dict):
    with httpx.Client(timeout=10.0) as client:
        r = client.post(f"{API_URL}{path}", json=data)
        r.raise_for_status()
        return r.json()


def api_put(path: str, data: dict):
    with httpx.Client(timeout=10.0) as client:
        r = client.put(f"{API_URL}{path}", json=data)
        r.raise_for_status()
        return r.json()


def api_patch(path: str):
    with httpx.Client(timeout=10.0) as client:
        r = client.patch(f"{API_URL}{path}")
        r.raise_for_status()
        return r.json()


def api_delete(path: str):
    with httpx.Client(timeout=10.0) as client:
        r = client.delete(f"{API_URL}{path}")
        r.raise_for_status()


st.set_page_config(page_title="IMS Dashboard", page_icon="📦", layout="wide")
st.title("📦 Inventory Management System")

try:
    metrics = api_get("/products/metrics/summary")
except Exception as exc:
    st.error(f"Cannot connect to backend at {API_URL}. Is the API running?  \n`{exc}`")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Total Products", metrics["total_products"])
col2.metric("Total Valuation", f"${metrics['total_valuation']:,.2f}")
col3.metric("Out of Stock", metrics["out_of_stock_count"])

st.divider()

st.subheader("Product Inventory")
fcol1, fcol2 = st.columns(2)
with fcol1:
    search = st.text_input("🔍 Search by name or SKU", placeholder="e.g. keyboard")
with fcol2:
    category_filter = st.text_input(
        "🏷️ Filter by category", placeholder="e.g. Electronics"
    )

try:
    params: dict = {}
    if search:
        params["search"] = search
    if category_filter:
        params["category"] = category_filter
    products: list[dict] = api_get("/products/", params=params or None)
except Exception as exc:
    st.error(f"Failed to load products: {exc}")
    products = []

if products:
    df = pd.DataFrame(products).rename(
        columns={
            "_id": "ID",
            "name": "Name",
            "sku": "SKU",
            "price": "Price ($)",
            "stock": "Stock",
            "category": "Category",
        }
    )
    st.dataframe(
        df[["ID", "Name", "SKU", "Price ($)", "Stock", "Category"]],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Actions")
    product_options = {f"{p['name']}  —  {p['sku']}": p["_id"] for p in products}
    selected_label = st.selectbox("Select a product", options=list(product_options))
    selected_id = product_options[selected_label]
    selected = next(p for p in products if p["_id"] == selected_id)

    act1, act2, act3 = st.columns(3)

    with act1:
        st.markdown("**Quick Restock**")
        if st.button("➕ Restock +10 units", type="primary", use_container_width=True):
            try:
                api_patch(f"/products/{selected_id}/restock")
                st.success("Restocked! Stock increased by 10.")
                st.rerun()
            except Exception as exc:
                st.error(f"Restock failed: {exc}")

    with act2:
        with st.expander("✏️ Edit product"):
            with st.form("edit_form"):
                new_name = st.text_input("Name", value=selected["name"])
                new_price = st.number_input(
                    "Price ($)", value=float(selected["price"]), min_value=0.01
                )
                new_stock = st.number_input(
                    "Stock", value=int(selected["stock"]), min_value=0
                )
                new_category = st.text_input("Category", value=selected["category"])
                if st.form_submit_button("Save changes", use_container_width=True):
                    try:
                        api_put(
                            f"/products/{selected_id}",
                            {
                                "name": new_name,
                                "price": new_price,
                                "stock": new_stock,
                                "category": new_category,
                            },
                        )
                        st.success("Product updated.")
                        st.rerun()
                    except httpx.HTTPStatusError as exc:
                        detail = exc.response.json().get("detail", str(exc))
                        st.error(f"Update failed: {detail}")

    with act3:
        with st.expander("🗑️ Delete product"):
            st.warning(
                f"You are about to permanently delete **{selected['name']}**. "
                "This cannot be undone."
            )
            if st.button("Confirm delete", type="secondary", use_container_width=True):
                try:
                    api_delete(f"/products/{selected_id}")
                    st.success("Product deleted.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Delete failed: {exc}")

else:
    st.info("No products found. Add one below or adjust your search.")

st.divider()

st.subheader("Add New Product")
with st.form("add_form"):
    acol1, acol2 = st.columns(2)
    with acol1:
        name = st.text_input("Product name *")
        sku = st.text_input("SKU *", placeholder="ELEC-KBD-9042")
        price = st.number_input("Price ($) *", min_value=0.01, value=1.00, step=0.01)
    with acol2:
        stock = st.number_input("Initial stock *", min_value=0, value=0, step=1)
        category = st.text_input("Category *")
        st.caption("SKU format: `CAT-PROD-XXXX`  e.g. `ELEC-KBD-9042`")

    submitted = st.form_submit_button("➕ Add product", type="primary")
    if submitted:
        if not all([name.strip(), sku.strip(), category.strip()]):
            st.error("All fields marked * are required.")
        else:
            try:
                api_post(
                    "/products/",
                    {
                        "name": name.strip(),
                        "sku": sku.strip(),
                        "price": price,
                        "stock": stock,
                        "category": category.strip(),
                    },
                )
                st.success(f"Product **{name}** added successfully!")
                st.rerun()
            except httpx.HTTPStatusError as exc:
                detail = exc.response.json().get("detail", str(exc))
                st.error(f"Error: {detail}")
            except Exception as exc:
                st.error(f"Failed to add product: {exc}")
