from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    create_engine,
)

DB_URL = "postgresql://postgres:1@localhost:5432/bicycle_store"

engine = create_engine(DB_URL, pool_pre_ping=True)

md = MetaData()

roles = Table(
    "roles",
    md,
    Column("role_id", Integer, primary_key=True),
    Column("name", String(100), nullable=False),
)

users = Table(
    "users",
    md,
    Column("user_id", Integer, primary_key=True),
    Column("role_id", ForeignKey("roles.role_id"), nullable=False),
    Column("full_name", String(255), nullable=False),
    Column("login", String(255), nullable=False),
    Column("password", String(255), nullable=False),
)

suppliers = Table(
    "suppliers",
    md,
    Column("supplier_id", Integer, primary_key=True),
    Column("name", String(255), nullable=False),
)

manufacturers = Table(
    "manufacturers",
    md,
    Column("manufacturer_id", Integer, primary_key=True),
    Column("name", String(255), nullable=False),
)

categories = Table(
    "categories",
    md,
    Column("category_id", Integer, primary_key=True),
    Column("name", String(255), nullable=False),
)

pickup_points = Table(
    "pickup_points",
    md,
    Column("pickup_point_id", Integer, primary_key=True),
    Column("address", String(500), nullable=False),
)

order_statuses = Table(
    "order_statuses",
    md,
    Column("status_id", Integer, primary_key=True),
    Column("name", String(100), nullable=False),
)

products = Table(
    "products",
    md,
    Column("product_id", Integer, primary_key=True),
    Column("article", String(20), nullable=False),
    Column("name", String(500), nullable=False),
    Column("unit_name", String(50), nullable=False),
    Column("price", Numeric(10, 2), nullable=False),
    Column("supplier_id", ForeignKey("suppliers.supplier_id"), nullable=False),
    Column("manufacturer_id", ForeignKey("manufacturers.manufacturer_id"), nullable=False),
    Column("category_id", ForeignKey("categories.category_id"), nullable=False),
    Column("discount_percent", Integer, nullable=False),
    Column("stock_quantity", Integer, nullable=False),
    Column("description", Text),
    Column("image_path", String(255)),
)

orders = Table(
    "orders",
    md,
    Column("order_id", Integer, primary_key=True),
    Column("order_date", Date, nullable=False),
    Column("delivery_date", Date, nullable=False),
    Column("pickup_point_id", ForeignKey("pickup_points.pickup_point_id"), nullable=False),
    Column("user_id", ForeignKey("users.user_id")),
    Column("receipt_code", String(20), nullable=False),
    Column("status_id", ForeignKey("order_statuses.status_id"), nullable=False),
)

order_items = Table(
    "order_items",
    md,
    Column("order_id", ForeignKey("orders.order_id"), primary_key=True),
    Column("product_id", ForeignKey("products.product_id"), primary_key=True),
    Column("quantity", Integer, nullable=False),
)

def get_one(query):
    with engine.connect() as connection:
        return connection.execute(query).mappings().first()

def get_all(query):
    with engine.connect() as connection:
        return connection.execute(query).mappings().all()
