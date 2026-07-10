import logging
from typing import Optional

from aiogram import F, Router, types
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import ADMIN_IDS
from database.db import Database
from keyboards.main_keyboards import get_main_menu_keyboard
from utils.states import AdminStates

router = Router()
logger = logging.getLogger("zyro.handlers.admin")


def get_admin_menu_keyboard():
    """Admin main menu."""
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Dashboard", callback_data="admin_dashboard")
    builder.button(text="📋 Pending Orders", callback_data="admin_pending_orders")
    builder.button(text="✅ Completed Orders", callback_data="admin_completed_orders")
    builder.button(text="🧾 Manage Payments", callback_data="admin_manage_payments")
    builder.button(text="🛍️ Manage Products", callback_data="admin_manage_products")
    builder.button(text="🎟️ Manage Coupons", callback_data="admin_manage_coupons")
    builder.button(text="👥 User Management", callback_data="admin_user_management")
    builder.button(text="📢 Broadcast", callback_data="admin_broadcast")
    builder.button(text="📈 Statistics", callback_data="admin_statistics")
    builder.button(text="🔙 Exit Admin", callback_data="admin_exit")
    builder.adjust(2)
    return builder.as_markup()


def admin_only(func):
    """Decorator to check if user is admin."""

    async def wrapper(message: types.Message, *args, **kwargs):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("❌ You don't have permission to use this command.")
            return
        return await func(message, *args, **kwargs)

    return wrapper


@router.message(Command("admin"))
@admin_only
async def admin_panel(message: types.Message, state: FSMContext):
    """Open admin panel."""
    await state.clear()
    admin_text = """
<b>🔐 Admin Panel</b>

Welcome to Zyro Admin Dashboard!
Manage products, orders, coupons, and users.

Select an option below:
"""
    await message.answer(admin_text, reply_markup=get_admin_menu_keyboard(), parse_mode=ParseMode.HTML)
    logger.info(f"Admin {message.from_user.id} opened admin panel")


@router.callback_query(F.data == "admin_dashboard")
async def admin_dashboard(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Show admin dashboard."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()
    await state.clear()

    pending_orders = await db.get_pending_orders()
    users_count = await db.get_total_users()
    total_orders = await db.get_total_orders()
    total_revenue = await db.get_total_revenue()
    completed_orders = await db.connection.execute("SELECT COUNT(*) FROM orders WHERE status = 'completed'")
    completed_result = await completed_orders.fetchone()
    completed_count = completed_result[0] if completed_result else 0

    dashboard_text = f"""
<b>📊 Admin Dashboard</b>

<b>Quick Stats:</b>
📋 Pending Orders: <b>{len(pending_orders)}</b>
✅ Completed Orders: <b>{completed_count}</b>
👥 Total Users: <b>{users_count}</b>
💰 Total Revenue: <b>${total_revenue:.2f}</b>

<b>Recent Activity:</b>
Latest pending orders are ready for review.

Use the menu below to manage your bot:
"""

    await callback.message.edit_text(dashboard_text, reply_markup=get_admin_menu_keyboard(), parse_mode=ParseMode.HTML)


@router.callback_query(F.data == "admin_pending_orders")
async def admin_pending_orders(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Show pending orders."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    pending_orders = await db.get_pending_orders()

    if not pending_orders:
        await callback.message.edit_text(
            "<b>📋 Pending Orders</b>\n\nNo pending orders at the moment.",
            reply_markup=get_admin_menu_keyboard(),
            parse_mode=ParseMode.HTML,
        )
        return

    builder = InlineKeyboardBuilder()
    orders_text = "<b>📋 Pending Orders:</b>\n\n"
    for order in pending_orders[:10]:  # Show first 10
        package = await db.get_package(order["package_id"])
        product = await db.get_product(package["product_id"])

        orders_text += f"""
<b>Order #{order['order_id']}</b>
   User ID: {order['user_id']}
   Product: {product['name']} - {package['name']}
   Player UID: {order['player_uid']}
   Amount: ${order['total_price']:.2f}
   Payment: {order['payment_method']} (Ref: {order['transaction_id']})
   Date: {order['created_at'][:10]}

"""
        builder.button(text=f"✅ Complete #{order['order_id']}", callback_data=f"admin_complete_order:{order['order_id']}")

    builder.button(text="🔙 Back", callback_data="admin_dashboard")
    builder.adjust(1)

    await callback.message.edit_text(
        orders_text,
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_completed_orders")
async def admin_completed_orders(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Show completed orders."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    async with db.connection.cursor() as cursor:
        await cursor.execute("SELECT * FROM orders WHERE status = 'completed' ORDER BY updated_at DESC LIMIT 10")
        completed = await cursor.fetchall()

    if not completed:
        await callback.message.edit_text(
            "<b>✅ Completed Orders</b>\n\nNo completed orders yet.",
            reply_markup=get_admin_menu_keyboard(),
            parse_mode=ParseMode.HTML,
        )
        return

    orders_text = "<b>✅ Completed Orders (Last 10):</b>\n\n"
    for row in completed:
        order_id, user_id, package_id, player_uid, quantity, total_price, status, payment_method, transaction_id, screenshot_path, coupon_id, created_at, updated_at = row
        package = await db.get_package(package_id)
        product = await db.get_product(package["product_id"])

        orders_text += f"""
<b>Order #{order_id}</b>
   User ID: {user_id}
   Product: {product['name']} - {package['name']}
   Amount: ${total_price:.2f}
   Completed: {updated_at[:10]}

"""

    await callback.message.edit_text(
        orders_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_manage_products")
async def admin_manage_products(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Manage products."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add Product", callback_data="admin_add_product")
    builder.button(text="➕ Add Package", callback_data="admin_add_package")
    builder.button(text="📋 View Products", callback_data="admin_view_products")
    builder.button(text="🔙 Back", callback_data="admin_dashboard")
    builder.adjust(1)

    await callback.message.edit_text(
        "<b>🛍️ Manage Products</b>\n\nChoose an option:",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_view_products")
async def admin_view_products(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """View all products."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    async with db.connection.cursor() as cursor:
        await cursor.execute("SELECT * FROM products ORDER BY category")
        products = await cursor.fetchall()

    if not products:
        await callback.message.edit_text(
            "📋 <b>Products</b>\n\nNo products found.",
            reply_markup=get_admin_menu_keyboard(),
            parse_mode=ParseMode.HTML,
        )
        return

    products_text = "<b>📋 All Products:</b>\n\n"
    for product_id, name, category, description, created_at in products:
        async with db.connection.cursor() as cursor:
            await cursor.execute("SELECT COUNT(*) FROM packages WHERE product_id = ?", (product_id,))
            count_result = await cursor.fetchone()
            package_count = count_result[0] if count_result else 0

        products_text += f"""
<b>#{product_id} - {name}</b>
   Category: {category}
   Packages: {package_count}
   Desc: {description[:50]}...

"""

    await callback.message.edit_text(
        products_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_manage_coupons")
async def admin_manage_coupons(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Manage coupons."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add Coupon", callback_data="admin_add_coupon")
    builder.button(text="📋 View Coupons", callback_data="admin_view_coupons")
    builder.button(text="🔙 Back", callback_data="admin_dashboard")
    builder.adjust(1)

    await callback.message.edit_text(
        "<b>🎟️ Manage Coupons</b>\n\nChoose an option:",
        reply_markup=builder.as_markup(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_manage_payments")
async def admin_manage_payments(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Manage payments."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    payments = await db.get_payments(limit=20)
    if not payments:
        await callback.message.edit_text(
            "<b>💳 Payment Management</b>\n\nNo payment records found.",
            reply_markup=get_admin_menu_keyboard(),
            parse_mode=ParseMode.HTML,
        )
        return

    payments_text = "<b>💳 Recent Payments:</b>\n\n"
    for payment in payments:
        payments_text += f"""
<b>Payment #{payment['payment_id']}</b>
   Order ID: {payment['order_id']}
   User ID: {payment['user_id']}
   Amount: ${payment['amount']:.2f}
   Method: {payment['method']}
   Status: {payment['status']}
   Date: {payment['created_at'][:10]}

"""

    await callback.message.edit_text(
        payments_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("admin_complete_order:"))
async def admin_complete_order(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Complete a pending order."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()
    order_id = int(callback.data.split(":", 1)[1])
    await db.update_order_status(order_id, "completed")

    await callback.message.edit_text(
        f"<b>✅ Order #{order_id} marked as completed.</b>\n\nUse the admin panel to review other orders.",
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_view_coupons")
async def admin_view_coupons(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """View all coupons."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    async with db.connection.cursor() as cursor:
        await cursor.execute("SELECT * FROM coupons ORDER BY created_at DESC")
        coupons = await cursor.fetchall()

    if not coupons:
        await callback.message.edit_text(
            "🎟️ <b>Coupons</b>\n\nNo coupons found.",
            reply_markup=get_admin_menu_keyboard(),
            parse_mode=ParseMode.HTML,
        )
        return

    coupons_text = "<b>🎟️ All Coupons:</b>\n\n"
    for coupon_id, code, discount_percent, discount_amount, max_uses, used_count, valid_from, valid_until, is_active, created_at in coupons:
        discount_text = f"{discount_percent}%" if discount_percent else f"${discount_amount}"
        status = "✅ Active" if is_active else "❌ Inactive"

        coupons_text += f"""
<b>#{coupon_id} - {code}</b>
   Discount: {discount_text}
   Uses: {used_count}/{max_uses if max_uses else '∞'}
   Status: {status}

"""

    await callback.message.edit_text(
        coupons_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_add_coupon")
async def admin_add_coupon(callback: types.CallbackQuery, state: FSMContext):
    """Start coupon creation flow."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()
    await state.set_state(AdminStates.adding_coupon)

    await callback.message.edit_text(
        "<b>➕ Add Coupon</b>\n\nSend coupon details in this format:\n<code>CODE|discount_percent|discount_amount|max_uses|YYYY-MM-DD|YYYY-MM-DD</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(AdminStates.adding_coupon)
async def admin_add_coupon_message(message: types.Message, state: FSMContext, db: Database):
    """Create a new coupon from admin input."""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Unauthorized")
        return

    parts = [part.strip() for part in message.text.split("|")]
    if len(parts) != 6:
        await message.answer(
            "❌ Invalid format. Use: CODE|discount_percent|discount_amount|max_uses|valid_from|valid_until",
        )
        return

    code, discount_percent, discount_amount, max_uses, valid_from, valid_until = parts
    discount_percent_value = float(discount_percent) if discount_percent else None
    discount_amount_value = float(discount_amount) if discount_amount else None
    max_uses_value = int(max_uses) if max_uses else None

    await db.add_coupon(
        code=code,
        discount_percent=discount_percent_value,
        discount_amount=discount_amount_value,
        max_uses=max_uses_value,
        valid_from=valid_from or None,
        valid_until=valid_until or None,
    )

    await message.answer(
        f"✅ Coupon <b>{code}</b> added successfully.",
        parse_mode=ParseMode.HTML,
        reply_markup=get_admin_menu_keyboard(),
    )
    await state.clear()


@router.callback_query(F.data == "admin_user_management")
async def admin_user_management(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """User management."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    async with db.connection.cursor() as cursor:
        await cursor.execute("SELECT COUNT(*) FROM users")
        users_count = await cursor.fetchone()
        total_users = users_count[0] if users_count else 0

        await cursor.execute("SELECT COUNT(*) FROM orders")
        orders_count = await cursor.fetchone()
        total_orders = orders_count[0] if orders_count else 0

    user_text = f"""
<b>👥 User Management</b>

<b>Statistics:</b>
👥 Total Users: {total_users}
📋 Total Orders: {total_orders}
💰 Total Revenue: (calculating...)

<b>User Insights:</b>
New users this week: (calculating...)
Active users (orders): (calculating...)
"""

    await callback.message.edit_text(
        user_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_menu(callback: types.CallbackQuery, state: FSMContext):
    """Broadcast menu."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()
    await state.set_state(AdminStates.broadcasting)

    await callback.message.edit_text(
        "<b>📢 Broadcast Message</b>\n\nEnter the message you want to broadcast to all users:",
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_add_product")
async def admin_add_product(callback: types.CallbackQuery, state: FSMContext):
    """Start product creation flow."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()
    await state.set_state(AdminStates.adding_product)

    await callback.message.edit_text(
        "<b>➕ Add Product</b>\n\nSend product details in the format:\n<code>Name|category|description</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(AdminStates.adding_product)
async def admin_add_product_message(message: types.Message, state: FSMContext, db: Database):
    """Handle new product message."""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Unauthorized")
        return

    parts = [part.strip() for part in message.text.split("|")]
    if len(parts) != 3:
        await message.answer(
            "❌ Invalid format. Use: Name|category|description",
        )
        return

    name, category, description = parts
    await db.add_product(name=name, category=category, description=description)

    await message.answer(
        f"✅ Product <b>{name}</b> added successfully.",
        parse_mode=ParseMode.HTML,
        reply_markup=get_admin_menu_keyboard(),
    )
    await state.clear()


@router.callback_query(F.data == "admin_add_package")
async def admin_add_package(callback: types.CallbackQuery, state: FSMContext):
    """Start package creation flow."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()
    await state.set_state(AdminStates.adding_package)

    await callback.message.edit_text(
        "<b>➕ Add Package</b>\n\nSend package details in the format:\n<code>product_id|name|price|description</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(AdminStates.adding_package)
async def admin_add_package_message(message: types.Message, state: FSMContext, db: Database):
    """Handle new package message."""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Unauthorized")
        return

    parts = [part.strip() for part in message.text.split("|")]
    if len(parts) != 4:
        await message.answer(
            "❌ Invalid format. Use: product_id|name|price|description",
        )
        return

    product_id_str, name, price_str, description = parts
    try:
        product_id = int(product_id_str)
        price = float(price_str)
    except ValueError:
        await message.answer("❌ product_id must be a number and price must be numeric.")
        return

    await db.add_package(product_id=product_id, name=name, price=price, description=description)

    await message.answer(
        f"✅ Package <b>{name}</b> added to product <b>{product_id}</b>.",
        parse_mode=ParseMode.HTML,
        reply_markup=get_admin_menu_keyboard(),
    )
    await state.clear()


@router.message(AdminStates.broadcasting)
async def broadcast_message(message: types.Message, state: FSMContext, db: Database):
    """Handle broadcast message."""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ You don't have permission.")
        return

    broadcast_text = message.text

    # Get all users
    async with db.connection.cursor() as cursor:
        await cursor.execute("SELECT user_id FROM users")
        users = await cursor.fetchall()

    if not users:
        await message.answer("❌ No users to broadcast to.")
        await state.clear()
        return

    success_count = 0
    for (user_id,) in users:
        try:
            await message.bot.send_message(
                user_id,
                f"<b>📢 Announcement from Zyro:</b>\n\n{broadcast_text}",
                parse_mode=ParseMode.HTML,
            )
            success_count += 1
        except Exception as e:
            logger.warning(f"Failed to send broadcast to user {user_id}: {e}")

    await message.answer(
        f"✅ Broadcast sent to <b>{success_count}</b> users!",
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )
    await state.clear()
    logger.info(f"Admin {message.from_user.id} broadcasted to {success_count} users")


@router.callback_query(F.data == "admin_statistics")
async def admin_statistics(callback: types.CallbackQuery, db: Database, state: FSMContext):
    """Show statistics."""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Unauthorized", show_alert=True)
        return

    await callback.answer()

    users = await db.get_total_users()
    orders = await db.get_total_orders()
    completed = await db.connection.execute("SELECT COUNT(*) FROM orders WHERE status = 'completed'")
    completed_result = await completed.fetchone()
    completed_count = completed_result[0] if completed_result else 0
    pending = await db.connection.execute("SELECT COUNT(*) FROM orders WHERE status = 'pending'")
    pending_result = await pending.fetchone()
    pending_count = pending_result[0] if pending_result else 0
    revenue = await db.get_total_revenue()

    stats_text = f"""
<b>📈 Statistics</b>

<b>Users:</b>
👥 Total: {users}

<b>Orders:</b>
📋 Total: {orders}
✅ Completed: {completed_count}
⏳ Pending: {pending_count}

<b>Revenue:</b>
💰 Total: ${revenue:.2f}
📊 Average Order: ${revenue / orders:.2f if orders > 0 else 0}
"""

    await callback.message.edit_text(
        stats_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "admin_exit")
async def admin_exit(callback: types.CallbackQuery, state: FSMContext):
    """Exit admin panel."""
    await callback.answer()
    await state.clear()
    await callback.message.edit_text(
        "👋 Admin panel closed.\n\nReturning to main menu...",
        reply_markup=get_main_menu_keyboard(),
    )
