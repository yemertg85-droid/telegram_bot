import asyncio
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import aiosqlite

from config import DB_PATH

logger = logging.getLogger("zyro.db")


class Database:
    """SQLite database handler for Zyro bot."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.connection: Optional[aiosqlite.Connection] = None
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    async def initialize(self) -> None:
        """Initialize the database and create tables if they don't exist."""
        self.connection = await aiosqlite.connect(self.db_path)
        await self._create_tables()
        logger.info(f"Database initialized at {self.db_path}")

    async def _create_tables(self) -> None:
        """Create all necessary tables."""
        async with self.connection.cursor() as cursor:
            # Users table
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Products table
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Packages table (variants/tiers of products)
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS packages (
                    package_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(product_id) REFERENCES products(product_id)
                )
                """
            )

            # Orders table
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    package_id INTEGER NOT NULL,
                    player_uid TEXT NOT NULL,
                    quantity INTEGER DEFAULT 1,
                    total_price REAL NOT NULL,
                    status TEXT DEFAULT 'pending',
                    payment_method TEXT,
                    transaction_id TEXT,
                    screenshot_path TEXT,
                    coupon_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(user_id),
                    FOREIGN KEY(package_id) REFERENCES packages(package_id),
                    FOREIGN KEY(coupon_id) REFERENCES coupons(coupon_id)
                )
                """
            )

            # Payments table
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS payments (
                    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    method TEXT NOT NULL,
                    transaction_id TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(order_id) REFERENCES orders(order_id),
                    FOREIGN KEY(user_id) REFERENCES users(user_id)
                )
                """
            )

            # Coupons table
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS coupons (
                    coupon_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL UNIQUE,
                    discount_percent REAL,
                    discount_amount REAL,
                    max_uses INTEGER,
                    used_count INTEGER DEFAULT 0,
                    valid_from TIMESTAMP,
                    valid_until TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Admins table
            await cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS admins (
                    admin_id INTEGER PRIMARY KEY,
                    role TEXT DEFAULT 'admin',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            await self.connection.commit()
            logger.info("All tables created successfully")

    async def add_user(
        self, user_id: int, username: Optional[str] = None, first_name: Optional[str] = None, last_name: Optional[str] = None
    ) -> None:
        """Add or update a user."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT OR REPLACE INTO users (user_id, username, first_name, last_name, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (user_id, username, first_name, last_name),
            )
            await self.connection.commit()

    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = await cursor.fetchone()
            if row:
                return {
                    "user_id": row[0],
                    "username": row[1],
                    "first_name": row[2],
                    "last_name": row[3],
                    "created_at": row[4],
                    "updated_at": row[5],
                }
        return None

    async def add_product(self, name: str, category: str, description: Optional[str] = None) -> int:
        """Add a product."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO products (name, category, description)
                VALUES (?, ?, ?)
                """,
                (name, category, description),
            )
            await self.connection.commit()
            return cursor.lastrowid

    async def get_products_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get products by category."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM products WHERE category = ?", (category,))
            rows = await cursor.fetchall()
            return [
                {"product_id": row[0], "name": row[1], "category": row[2], "description": row[3], "created_at": row[4]}
                for row in rows
            ]

    async def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        """Get product by ID."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            row = await cursor.fetchone()
            if row:
                return {
                    "product_id": row[0],
                    "name": row[1],
                    "category": row[2],
                    "description": row[3],
                    "created_at": row[4],
                }
        return None

    async def add_package(self, product_id: int, name: str, price: float, description: Optional[str] = None) -> int:
        """Add a package (variant) for a product."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO packages (product_id, name, price, description)
                VALUES (?, ?, ?, ?)
                """,
                (product_id, name, price, description),
            )
            await self.connection.commit()
            return cursor.lastrowid

    async def get_packages_by_product(self, product_id: int) -> List[Dict[str, Any]]:
        """Get all packages for a product."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM packages WHERE product_id = ?", (product_id,))
            rows = await cursor.fetchall()
            return [
                {
                    "package_id": row[0],
                    "product_id": row[1],
                    "name": row[2],
                    "price": row[3],
                    "description": row[4],
                    "created_at": row[5],
                }
                for row in rows
            ]

    async def get_package(self, package_id: int) -> Optional[Dict[str, Any]]:
        """Get package by ID."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM packages WHERE package_id = ?", (package_id,))
            row = await cursor.fetchone()
            if row:
                return {
                    "package_id": row[0],
                    "product_id": row[1],
                    "name": row[2],
                    "price": row[3],
                    "description": row[4],
                    "created_at": row[5],
                }
        return None

    async def create_order(
        self,
        user_id: int,
        package_id: int,
        player_uid: str,
        quantity: int = 1,
        coupon_id: Optional[int] = None,
    ) -> int:
        """Create a new order."""
        package = await self.get_package(package_id)
        if not package:
            raise ValueError(f"Package {package_id} not found")

        total_price = package["price"] * quantity

        # Apply coupon if provided
        if coupon_id:
            coupon = await self.get_coupon(coupon_id)
            if coupon and coupon["is_active"]:
                if coupon["discount_percent"]:
                    total_price *= (1 - coupon["discount_percent"] / 100)
                elif coupon["discount_amount"]:
                    total_price -= coupon["discount_amount"]

        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO orders (user_id, package_id, player_uid, quantity, total_price, coupon_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, package_id, player_uid, quantity, total_price, coupon_id),
            )
            await self.connection.commit()
            return cursor.lastrowid

    async def get_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        """Get order by ID."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
            row = await cursor.fetchone()
            if row:
                return {
                    "order_id": row[0],
                    "user_id": row[1],
                    "package_id": row[2],
                    "player_uid": row[3],
                    "quantity": row[4],
                    "total_price": row[5],
                    "status": row[6],
                    "payment_method": row[7],
                    "transaction_id": row[8],
                    "screenshot_path": row[9],
                    "coupon_id": row[10],
                    "created_at": row[11],
                    "updated_at": row[12],
                }
        return None

    async def get_user_orders(self, user_id: int, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get orders for a user."""
        async with self.connection.cursor() as cursor:
            if status:
                await cursor.execute("SELECT * FROM orders WHERE user_id = ? AND status = ? ORDER BY created_at DESC", (user_id, status))
            else:
                await cursor.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
            rows = await cursor.fetchall()
            return [
                {
                    "order_id": row[0],
                    "user_id": row[1],
                    "package_id": row[2],
                    "player_uid": row[3],
                    "quantity": row[4],
                    "total_price": row[5],
                    "status": row[6],
                    "payment_method": row[7],
                    "transaction_id": row[8],
                    "screenshot_path": row[9],
                    "coupon_id": row[10],
                    "created_at": row[11],
                    "updated_at": row[12],
                }
                for row in rows
            ]

    async def get_pending_orders(self) -> List[Dict[str, Any]]:
        """Get all pending orders (admin view)."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM orders WHERE status = 'pending' ORDER BY created_at ASC")
            rows = await cursor.fetchall()
            return [
                {
                    "order_id": row[0],
                    "user_id": row[1],
                    "package_id": row[2],
                    "player_uid": row[3],
                    "quantity": row[4],
                    "total_price": row[5],
                    "status": row[6],
                    "payment_method": row[7],
                    "transaction_id": row[8],
                    "screenshot_path": row[9],
                    "coupon_id": row[10],
                    "created_at": row[11],
                    "updated_at": row[12],
                }
                for row in rows
            ]

    async def update_order_status(
        self,
        order_id: int,
        status: str,
        payment_method: Optional[str] = None,
        transaction_id: Optional[str] = None,
        screenshot_path: Optional[str] = None,
    ) -> None:
        """Update order status and payment details."""
        update_fields = ["status = ?", "updated_at = CURRENT_TIMESTAMP"]
        values = [status]

        if payment_method is not None:
            update_fields.append("payment_method = ?")
            values.append(payment_method)
        if transaction_id is not None:
            update_fields.append("transaction_id = ?")
            values.append(transaction_id)
        if screenshot_path is not None:
            update_fields.append("screenshot_path = ?")
            values.append(screenshot_path)

        values.append(order_id)

        query = f"UPDATE orders SET {', '.join(update_fields)} WHERE order_id = ?"
        async with self.connection.cursor() as cursor:
            await cursor.execute(query, tuple(values))
            await self.connection.commit()

    async def create_payment(
        self,
        order_id: int,
        user_id: int,
        amount: float,
        method: str,
        transaction_id: Optional[str] = None,
        status: str = "pending",
    ) -> int:
        """Create a payment record."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO payments (order_id, user_id, amount, method, transaction_id, status)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (order_id, user_id, amount, method, transaction_id, status),
            )
            await self.connection.commit()
            return cursor.lastrowid

    async def get_payments(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent payments."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                "SELECT * FROM payments ORDER BY created_at DESC LIMIT ?",
                (limit,),
            )
            rows = await cursor.fetchall()
            return [
                {
                    "payment_id": row[0],
                    "order_id": row[1],
                    "user_id": row[2],
                    "amount": row[3],
                    "method": row[4],
                    "transaction_id": row[5],
                    "status": row[6],
                    "created_at": row[7],
                    "updated_at": row[8],
                }
                for row in rows
            ]

    async def get_total_users(self) -> int:
        """Get the total number of registered users."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT COUNT(*) FROM users")
            row = await cursor.fetchone()
            return row[0] if row else 0

    async def get_total_revenue(self) -> float:
        """Get total revenue from completed orders."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT SUM(total_price) FROM orders WHERE status = 'completed'")
            row = await cursor.fetchone()
            return float(row[0] or 0)

    async def get_total_orders(self) -> int:
        """Get total number of orders."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT COUNT(*) FROM orders")
            row = await cursor.fetchone()
            return row[0] if row else 0

    async def add_coupon(
        self,
        code: str,
        discount_percent: Optional[float] = None,
        discount_amount: Optional[float] = None,
        max_uses: Optional[int] = None,
        valid_from: Optional[str] = None,
        valid_until: Optional[str] = None,
    ) -> int:
        """Add a coupon."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO coupons (code, discount_percent, discount_amount, max_uses, valid_from, valid_until)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (code, discount_percent, discount_amount, max_uses, valid_from, valid_until),
            )
            await self.connection.commit()
            return cursor.lastrowid

    async def get_coupon(self, coupon_id: int) -> Optional[Dict[str, Any]]:
        """Get coupon by ID."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM coupons WHERE coupon_id = ?", (coupon_id,))
            row = await cursor.fetchone()
            if row:
                return {
                    "coupon_id": row[0],
                    "code": row[1],
                    "discount_percent": row[2],
                    "discount_amount": row[3],
                    "max_uses": row[4],
                    "used_count": row[5],
                    "valid_from": row[6],
                    "valid_until": row[7],
                    "is_active": row[8],
                    "created_at": row[9],
                }
        return None

    async def get_coupon_by_code(self, code: str) -> Optional[Dict[str, Any]]:
        """Get coupon by code."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT * FROM coupons WHERE code = ? AND is_active = 1", (code,))
            row = await cursor.fetchone()
            if row:
                return {
                    "coupon_id": row[0],
                    "code": row[1],
                    "discount_percent": row[2],
                    "discount_amount": row[3],
                    "max_uses": row[4],
                    "used_count": row[5],
                    "valid_from": row[6],
                    "valid_until": row[7],
                    "is_active": row[8],
                    "created_at": row[9],
                }
        return None

    async def add_admin(self, admin_id: int, role: str = "admin") -> None:
        """Add an admin."""
        async with self.connection.cursor() as cursor:
            await cursor.execute(
                """
                INSERT OR IGNORE INTO admins (admin_id, role)
                VALUES (?, ?)
                """,
                (admin_id, role),
            )
            await self.connection.commit()

    async def is_admin(self, user_id: int) -> bool:
        """Check if user is an admin."""
        async with self.connection.cursor() as cursor:
            await cursor.execute("SELECT 1 FROM admins WHERE admin_id = ?", (user_id,))
            return await cursor.fetchone() is not None

    async def seed_default_products(self) -> None:
        """Seed default products and packages."""
        async with self.connection.cursor() as cursor:
            # Check if products already exist
            await cursor.execute("SELECT COUNT(*) FROM products")
            result = await cursor.fetchone()
            if result and result[0] > 0:
                return

            products_data = [
                # Game Top-Ups
                ("PUBG UC", "game_topups", "PUBG UC Vouchers"),
                ("Free Fire Diamonds LATAM", "game_topups", "Free Fire Diamond Packages for LATAM"),
                ("Free Fire Diamonds MENA", "game_topups", "Free Fire Diamond Packages for MENA"),
                ("Free Fire Membership", "game_topups", "Free Fire Premium Membership"),
                ("COD CP", "game_topups", "Call of Duty CP"),
                ("eFootball Coins", "game_topups", "eFootball In-Game Coins"),
                ("TikTok Coins", "game_topups", "TikTok Live Coins"),
                ("Blood Strike", "game_topups", "Blood Strike Top-Up"),
                ("Delta Force", "game_topups", "Delta Force Top-Up"),
                ("BIGO Live", "game_topups", "BIGO Live Diamonds"),
                ("Poppo Live", "game_topups", "Poppo Live Beans"),
                # Gift Cards
                ("Roblox Gift Card", "gift_cards", "Roblox Robux Card"),
                ("Steam Gift Card", "gift_cards", "Steam Wallet Card"),
                ("Razer Gold", "gift_cards", "Razer Gold Card"),
                ("PlayStation USA", "gift_cards", "PlayStation Network USA Card"),
                ("Apple iTunes USA", "gift_cards", "Apple iTunes USA Card"),
                # Premium Services
                ("GearUP Booster", "premium_services", "GearUP Gaming Booster"),
                ("Telegram Premium", "premium_services", "Telegram Premium Subscription"),
                ("Discord Nitro", "premium_services", "Discord Nitro Subscription"),
                ("Premium Editing Asset Pack", "premium_services", "Premium Video Editing Assets"),
                ("Video Editing Service", "premium_services", "Professional Video Editing"),
                ("Thumbnail Design Service", "premium_services", "Custom Thumbnail Design"),
                ("YouTube Branding Service", "premium_services", "Complete YouTube Channel Branding"),
            ]

            for name, category, description in products_data:
                await cursor.execute(
                    "INSERT INTO products (name, category, description) VALUES (?, ?, ?)",
                    (name, category, description),
                )

            await self.connection.commit()

            # Add packages for each product
            packages_data = [
                # PUBG
                (1, "100 UC", 1.99, "100 UC"),
                (1, "300 UC", 4.99, "300 UC"),
                (1, "1000 UC", 13.99, "1000 UC"),
                # Free Fire Diamonds LATAM
                (2, "100 Diamonds", 1.99, "100 FF Diamonds"),
                (2, "300 Diamonds", 4.99, "300 FF Diamonds"),
                (2, "1000 Diamonds", 13.99, "1000 FF Diamonds"),
                # Free Fire Diamonds MENA
                (3, "100 Diamonds", 1.99, "100 FF Diamonds"),
                (3, "300 Diamonds", 4.99, "300 FF Diamonds"),
                (3, "1000 Diamonds", 13.99, "1000 FF Diamonds"),
                # Free Fire Membership
                (4, "Monthly Pass", 9.99, "1 Month Free Fire Premium"),
                (4, "Quarterly Pass", 24.99, "3 Months Free Fire Premium"),
                # COD CP
                (5, "500 CP", 4.99, "500 CP"),
                (5, "1000 CP", 9.99, "1000 CP"),
                (5, "2400 CP", 19.99, "2400 CP"),
                # eFootball Coins
                (6, "500 Coins", 1.99, "500 eFootball Coins"),
                (6, "2000 Coins", 7.99, "2000 eFootball Coins"),
                (6, "5000 Coins", 19.99, "5000 eFootball Coins"),
                # TikTok Coins
                (7, "100 Coins", 0.99, "100 TikTok Coins"),
                (7, "500 Coins", 4.99, "500 TikTok Coins"),
                (7, "1000 Coins", 9.99, "1000 TikTok Coins"),
                # Blood Strike
                (8, "Starter Pack", 4.99, "Blood Strike Starter Bundle"),
                (8, "Pro Pack", 9.99, "Blood Strike Pro Bundle"),
                # Delta Force
                (9, "Starter Pack", 4.99, "Delta Force Starter Bundle"),
                (9, "Pro Pack", 9.99, "Delta Force Pro Bundle"),
                # BIGO Live
                (10, "500 Diamonds", 4.99, "500 BIGO Diamonds"),
                (10, "1000 Diamonds", 9.99, "1000 BIGO Diamonds"),
                # Poppo Live
                (11, "500 Beans", 4.99, "500 Poppo Beans"),
                (11, "1000 Beans", 9.99, "1000 Poppo Beans"),
                # Roblox
                (12, "$10 Card", 10.99, "Roblox $10 Gift Card"),
                (12, "$25 Card", 26.99, "Roblox $25 Gift Card"),
                (12, "$50 Card", 53.99, "Roblox $50 Gift Card"),
                # Steam
                (13, "$10 Card", 10.99, "Steam $10 Wallet Code"),
                (13, "$25 Card", 26.99, "Steam $25 Wallet Code"),
                (13, "$50 Card", 53.99, "Steam $50 Wallet Code"),
                # Razer Gold
                (14, "$10 Card", 10.99, "Razer Gold $10"),
                (14, "$25 Card", 26.99, "Razer Gold $25"),
                # PlayStation
                (15, "$10 Card", 11.99, "PSN USA $10 Card"),
                (15, "$25 Card", 27.99, "PSN USA $25 Card"),
                # iTunes
                (16, "$10 Card", 10.99, "iTunes $10 Card"),
                (16, "$25 Card", 26.99, "iTunes $25 Card"),
                # Premium Services
                (17, "1 Month", 4.99, "GearUP Booster 1 Month"),
                (17, "3 Months", 12.99, "GearUP Booster 3 Months"),
                (18, "1 Month", 3.99, "Telegram Premium 1 Month"),
                (18, "3 Months", 10.99, "Telegram Premium 3 Months"),
                (19, "1 Month", 9.99, "Discord Nitro 1 Month"),
                (19, "3 Months", 26.99, "Discord Nitro 3 Months"),
                (20, "Asset Pack", 14.99, "Premium Editing Assets Bundle"),
                (21, "Basic Edit", 24.99, "Basic Video Editing"),
                (21, "Premium Edit", 49.99, "Premium Video Editing"),
                (22, "Single Thumbnail", 9.99, "One Custom Thumbnail"),
                (22, "5 Thumbnails", 39.99, "5 Custom Thumbnails"),
                (23, "Full Branding", 99.99, "Complete YouTube Channel Branding"),
            ]

            for product_id, name, price, description in packages_data:
                await cursor.execute(
                    "INSERT INTO packages (product_id, name, price, description) VALUES (?, ?, ?, ?)",
                    (product_id, name, price, description),
                )

            await self.connection.commit()
            logger.info("Default products and packages seeded successfully")

    async def close(self) -> None:
        """Close the database connection."""
        if self.connection:
            await self.connection.close()
            logger.info("Database connection closed")
