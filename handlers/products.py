import logging
from typing import Optional

from aiogram import F, Router, types
from aiogram.enums import ParseMode
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext

from database.db import Database
from keyboards.main_keyboards import (
    get_game_topups_menu_keyboard,
    get_gift_cards_menu_keyboard,
    get_main_menu_keyboard,
    get_order_confirmation_keyboard,
    get_packages_keyboard,
    get_payment_method_keyboard,
    get_premium_services_menu_keyboard,
    get_products_menu_keyboard,
    get_remove_keyboard,
    get_skip_keyboard,
)
from utils.states import OrderStates

router = Router()
logger = logging.getLogger("zyro.handlers.products")


@router.message(F.text == "🛒 Products")
async def products_menu_handler(message: types.Message, state: FSMContext):
    """Show products menu."""
    await state.clear()
    await message.answer(
        "🛒 <b>Select a Category:</b>",
        reply_markup=get_products_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "product_category:game_topups")
async def game_topups_category(callback: types.CallbackQuery, state: FSMContext):
    """Show game top-ups category."""
    await callback.answer()
    await callback.message.edit_text(
        "🎮 <b>Game Top-Ups</b>\n\nSelect a game:",
        reply_markup=get_game_topups_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "product_category:gift_cards")
async def gift_cards_category(callback: types.CallbackQuery, state: FSMContext):
    """Show gift cards category."""
    await callback.answer()
    await callback.message.edit_text(
        "🎁 <b>Gift Cards</b>\n\nSelect a gift card:",
        reply_markup=get_gift_cards_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "product_category:premium_services")
async def premium_services_category(callback: types.CallbackQuery, state: FSMContext):
    """Show premium services category."""
    await callback.answer()
    await callback.message.edit_text(
        "👑 <b>Premium Services</b>\n\nSelect a service:",
        reply_markup=get_premium_services_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("product:"))
async def product_selected(callback: types.CallbackQuery, state: FSMContext, db: Database):
    """Handle product selection."""
    await callback.answer()
    product_id = int(callback.data.split(":")[1])

    # Store product in state
    await state.update_data(product_id=product_id)

    product = await db.get_product(product_id)
    packages = await db.get_packages_by_product(product_id)

    if not packages:
        await callback.message.answer("❌ No packages available for this product.")
        return

    product_text = f"<b>{product['name']}</b>\n\n{product['description']}\n\n<b>Select a package:</b>"

    await callback.message.edit_text(
        product_text,
        reply_markup=get_packages_keyboard(packages),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("package:"))
async def package_selected(callback: types.CallbackQuery, state: FSMContext, db: Database):
    """Handle package selection."""
    await callback.answer()
    package_id = int(callback.data.split(":")[1])

    # Store package in state
    await state.update_data(package_id=package_id)
    await state.set_state(OrderStates.entering_player_uid)

    package = await db.get_package(package_id)
    product_id = package["product_id"]
    product = await db.get_product(product_id)

    order_preview = f"""
<b>📋 Order Preview:</b>

<b>Product:</b> {product['name']}
<b>Package:</b> {package['name']}
<b>Price:</b> ${package['price']:.2f}

Now, please enter your <b>Player UID</b> or username for this product:
"""

    await callback.message.edit_text(order_preview, parse_mode=ParseMode.HTML)
    await callback.message.answer(
        "Enter your Player UID/Username:",
        reply_markup=get_remove_keyboard(),
    )


@router.message(OrderStates.entering_player_uid)
async def player_uid_entered(message: types.Message, state: FSMContext, db: Database):
    """Handle player UID entry."""
    player_uid = message.text.strip()

    if not player_uid or len(player_uid) > 100:
        await message.answer("❌ Invalid Player UID. Please try again (max 100 characters).")
        return

    await state.update_data(player_uid=player_uid)
    await state.set_state(OrderStates.confirming_order)

    data = await state.get_data()
    package_id = data["package_id"]
    package = await db.get_package(package_id)
    product = await db.get_product(package["product_id"])

    confirmation_text = f"""
<b>✅ Order Summary:</b>

<b>Product:</b> {product['name']}
<b>Package:</b> {package['name']}
<b>Player UID:</b> {player_uid}
<b>Price:</b> ${package['price']:.2f}

<b>Is everything correct?</b>
"""

    await message.answer(
        confirmation_text,
        reply_markup=get_order_confirmation_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "confirm_order", OrderStates.confirming_order)
async def order_confirmed(callback: types.CallbackQuery, state: FSMContext, db: Database):
    """Handle order confirmation."""
    await callback.answer()

    data = await state.get_data()
    user_id = callback.from_user.id
    package_id = data["package_id"]
    player_uid = data["player_uid"]

    # Create order
    order_id = await db.create_order(user_id, package_id, player_uid)
    await state.update_data(order_id=order_id)
    await state.set_state(OrderStates.choosing_payment_method)

    payment_text = """
<b>💳 Select Payment Method:</b>

Choose your preferred payment method:
"""

    await callback.message.edit_text(
        payment_text,
        reply_markup=get_payment_method_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data.startswith("payment_method:"), OrderStates.choosing_payment_method)
async def payment_method_selected(callback: types.CallbackQuery, state: FSMContext, db: Database):
    """Handle payment method selection."""
    await callback.answer()
    payment_method = callback.data.split(":")[1]

    await state.update_data(payment_method=payment_method)
    await state.set_state(OrderStates.uploading_screenshot)

    data = await state.get_data()
    order_id = data["order_id"]

    instruction_text = f"""
<b>📸 Payment Instructions:</b>

<b>Payment Method:</b> {payment_method.replace('_', ' ').upper()}

Please send a screenshot or photo of your payment transaction:

1. Make the payment using the selected method
2. Take a screenshot of the confirmation
3. Send it to this bot

<b>Order ID:</b> #{order_id}
"""

    await callback.message.edit_text(instruction_text, parse_mode=ParseMode.HTML)
    await callback.message.answer("Please upload your payment screenshot:")


@router.message(OrderStates.uploading_screenshot)
async def screenshot_uploaded(message: types.Message, state: FSMContext, db: Database):
    """Handle screenshot upload."""
    if message.photo:
        file_id = message.photo[-1].file_id
        data = await state.get_data()
        order_id = data.get("order_id")

        if order_id:
            await db.update_order_status(order_id, "pending", screenshot_path=file_id)

        await state.update_data(screenshot_file_id=file_id)
        await state.set_state(OrderStates.entering_transaction_id)

        await message.answer(
            "<b>✅ Screenshot received!</b>\n\nNow, please enter your <b>Transaction ID</b> (or reference code):",
            parse_mode=ParseMode.HTML,
        )
    else:
        await message.answer("❌ Please send a photo/screenshot.")


@router.message(OrderStates.entering_transaction_id)
async def transaction_id_entered(message: types.Message, state: FSMContext, db: Database):
    """Handle transaction ID entry."""
    transaction_id = message.text.strip()

    if not transaction_id or len(transaction_id) > 100:
        await message.answer("❌ Invalid Transaction ID. Please try again (max 100 characters).")
        return

    data = await state.get_data()
    user_id = message.from_user.id
    order_id = data["order_id"]
    payment_method = data["payment_method"]

    # Update order with payment details
    await db.update_order_status(order_id, "pending", payment_method, transaction_id)
    await db.create_payment(order_id, user_id, order["total_price"], payment_method, transaction_id)

    order = await db.get_order(order_id)
    package = await db.get_package(order["package_id"])
    product = await db.get_product(package["product_id"])

    success_text = f"""
<b>✅ Order Placed Successfully!</b>

<b>Order Details:</b>
📋 <b>Order ID:</b> #{order_id}
🎮 <b>Product:</b> {product['name']}
📦 <b>Package:</b> {package['name']}
💰 <b>Total:</b> ${order['total_price']:.2f}
⏳ <b>Status:</b> Pending (Awaiting Admin Approval)

<b>Transaction Details:</b>
💳 <b>Method:</b> {payment_method.replace('_', ' ').upper()}
🔖 <b>Reference:</b> {transaction_id}

Our admin team will review your payment and complete the order within 24 hours.
You'll receive a confirmation message once your order is processed.

Thank you for shopping with Zyro Creatives & Gaming Center! 🎮
"""

    await message.answer(success_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())
    logger.info(f"Order {order_id} created by user {user_id}")

    await state.clear()


@router.callback_query(F.data == "cancel_order")
async def cancel_order(callback: types.CallbackQuery, state: FSMContext):
    """Cancel order process."""
    await callback.answer()
    await state.clear()
    await callback.message.edit_text(
        "❌ Order cancelled.\n\n🛒 <b>Select a Category:</b>",
        reply_markup=get_products_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.callback_query(F.data == "back_to_main_menu")
async def back_to_main_menu(callback: types.CallbackQuery, state: FSMContext):
    """Go back to main menu."""
    await callback.answer()
    await state.clear()
    await callback.message.edit_text(
        "🏠 <b>Back to Main Menu</b>\n\nSelect an option below:",
        reply_markup=get_main_menu_keyboard(),
    )


@router.callback_query(F.data == "back_to_products")
async def back_to_products(callback: types.CallbackQuery, state: FSMContext):
    """Go back to products menu."""
    await callback.answer()
    await state.clear()
    await callback.message.edit_text(
        "🛒 <b>Select a Category:</b>",
        reply_markup=get_products_menu_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@router.message(F.text == "📦 My Orders")
async def my_orders_handler(message: types.Message, db: Database):
    """Show user's orders."""
    user_id = message.from_user.id
    orders = await db.get_user_orders(user_id)

    if not orders:
        await message.answer("📦 You don't have any orders yet.\n\nStart shopping now! 🛒", reply_markup=get_main_menu_keyboard())
        return

    orders_text = "<b>📦 Your Orders:</b>\n\n"
    for order in orders:
        package = await db.get_package(order["package_id"])
        product = await db.get_product(package["product_id"])

        status_emoji = {"pending": "⏳", "completed": "✅", "cancelled": "❌"}.get(order["status"], "❓")

        orders_text += f"""
{status_emoji} <b>Order #{order['order_id']}</b>
   {product['name']} - {package['name']}
   💰 ${order['total_price']:.2f}
   📅 {order['created_at'][:10]}

"""

    await message.answer(orders_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())


@router.message(F.text == "🎁 Coupons")
async def coupons_handler(message: types.Message):
    """Show coupons menu."""
    coupons_text = """
<b>🎁 Apply Coupon Code</b>

Have a coupon code? Use it to get discounts on your orders!

<b>How to use:</b>
1. Send your coupon code
2. Apply it during checkout
3. Get instant discount!

<b>Current Promotions:</b>
🎉 WELCOME10 - 10% off your first order
🎉 MEGA20 - 20% off on game top-ups over $50
🎉 SUMMER15 - 15% off all purchases

*Note: Coupons are applied during the order review step.
"""

    await message.answer(coupons_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())


@router.message(F.text == "💳 Payment")
async def payment_handler(message: types.Message):
    """Show payment methods."""
    payment_text = """
<b>💳 Payment Methods</b>

We accept multiple secure payment methods:

<b>💳 Credit/Debit Cards</b>
Visa, Mastercard, and all major cards
Fast & Secure processing

<b>🏦 Bank Transfer</b>
Direct transfer to our bank account
Reference: Your Order ID

<b>📱 Digital Wallets</b>
PayPal, Google Pay, Apple Pay
Quick and convenient

<b>🎮 Gift Cards</b>
Pay using Steam, Roblox, or other gift cards
Instant activation

<b>Security:</b>
✅ 256-bit SSL Encryption
✅ PCI DSS Compliant
✅ Your data is safe with us

<b>Questions?</b>
Contact our support team 24/7!
"""

    await message.answer(payment_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())
