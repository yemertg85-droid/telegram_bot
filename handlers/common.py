import logging
from typing import Optional

from aiogram import F, Router, types
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext

from database.db import Database
from keyboards.main_keyboards import get_main_menu_keyboard

router = Router()
logger = logging.getLogger("zyro.handlers.common")


@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext, db: Database):
    """Handle /start command."""
    user_id = message.from_user.id
    await db.add_user(
        user_id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
    )
    await state.clear()

    welcome_text = """
╔════════════════════════════════════════════╗
║  🎮 Welcome to Zyro Creatives & Gaming  🎮  ║
║         Center (@ZyroCreativesGamingBot)    ║
╚════════════════════════════════════════════╝

🌟 <b>Your Ultimate Gaming & Creative Hub!</b>

We provide:
🎮 <b>Game Top-Ups</b> - PUBG, Free Fire, COD, and more
🎁 <b>Gift Cards</b> - Steam, Roblox, PlayStation, and more
👑 <b>Premium Services</b> - Boosters, subscriptions, and creative services

💡 <b>Why Choose Us?</b>
✅ Fast & Reliable Service
✅ 24/7 Customer Support
✅ Secure Payment Processing
✅ Best Prices Guaranteed
✅ Exclusive Deals & Coupons

<b>Ready to get started?</b> Use the menu below to browse our products! 👇
"""

    await message.answer(welcome_text, reply_markup=get_main_menu_keyboard(), parse_mode=ParseMode.HTML)
    logger.info(f"User {user_id} started the bot")


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Handle /help command."""
    help_text = """
<b>📚 Help & Commands</b>

<b>Available Commands:</b>
/start - Start the bot
/help - Show this message
/orders - View your orders
/contact - Contact support

<b>Main Features:</b>
🛒 <b>Products</b> - Browse and purchase game items
📦 <b>My Orders</b> - Track your orders
🎁 <b>Coupons</b> - Apply discount codes
💳 <b>Payment</b> - View payment options
📞 <b>Contact Support</b> - Get help from our team
ℹ️ <b>About</b> - Learn more about Zyro

<b>Need help?</b> Use /contact to reach our support team 24/7
"""
    await message.answer(help_text, parse_mode=ParseMode.HTML)


@router.message(Command("orders"))
async def cmd_orders(message: types.Message, db: Database):
    """Handle /orders command."""
    user_id = message.from_user.id
    orders = await db.get_user_orders(user_id)

    if not orders:
        await message.answer("📦 You don't have any orders yet. Start shopping now!", reply_markup=get_main_menu_keyboard())
        return

    orders_text = "<b>📦 Your Orders:</b>\n\n"
    for order in orders:
        package = await db.get_package(order["package_id"])
        product = await db.get_product(package["product_id"]) if package else None

        status_emoji = {
            "pending": "⏳",
            "completed": "✅",
            "cancelled": "❌",
        }.get(order["status"], "❓")

        orders_text += f"""
{status_emoji} <b>Order #{order['order_id']}</b>
   Product: {product['name'] if product else 'Unknown'}
   Package: {package['name'] if package else 'Unknown'}
   Price: ${order['total_price']:.2f}
   Status: {order['status'].upper()}
   Date: {order['created_at']}
"""

    await message.answer(orders_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())


@router.message(F.text == "ℹ️ About")
async def about_handler(message: types.Message):
    """Handle About button."""
    about_text = """
<b>ℹ️ About Zyro Creatives & Gaming Center</b>

<b>🎮 Who We Are:</b>
Zyro is a leading platform for gaming top-ups, gift cards, and premium creative services. We serve millions of gamers worldwide with fast, secure, and affordable transactions.

<b>🌍 Service Regions:</b>
🌐 Global - Game Top-Ups & Gift Cards
🌎 LATAM & MENA - Free Fire Specialized Services

<b>💼 Services:</b>
✅ PUBG UC & Vouchers
✅ Free Fire Diamonds & Memberships
✅ Gaming Gift Cards (Steam, Roblox, PSN, etc.)
✅ Streaming Platform Coins
✅ Premium Subscriptions
✅ Creative Services (Video Editing, Thumbnails, etc.)

<b>📞 Contact Us:</b>
Email: support@zyrocreatives.com
Telegram: @ZyroSupport
Available 24/7 for your queries

<b>🔒 Security:</b>
We use secure payment gateways and protect your data with industry-standard encryption.

Thank you for choosing Zyro! 🙏
"""
    await message.answer(about_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())


@router.message(F.text == "📞 Contact Support")
async def contact_support_handler(message: types.Message):
    """Handle Contact Support button."""
    contact_text = """
<b>📞 Contact Our Support Team</b>

We're here to help 24/7! Choose your preferred method:

<b>📧 Email:</b>
support@zyrocreatives.com

<b>💬 Telegram:</b>
@ZyroSupport

<b>🕐 Response Time:</b>
Usually within 5-15 minutes

<b>❓ Common Issues:</b>
• Order delays? Check your order status
• Payment problems? Contact support
• Need help? Use /help command

We appreciate your business! 🎮
"""
    await message.answer(contact_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())


@router.message(Command("contact"))
async def cmd_contact(message: types.Message):
    """Handle /contact command."""
    contact_text = """
<b>📞 Contact Our Support Team</b>

We're here to help 24/7! Choose your preferred method:

<b>📧 Email:</b>
support@zyrocreatives.com

<b>💬 Telegram:</b>
@ZyroSupport

<b>🕐 Response Time:</b>
Usually within 5-15 minutes

<b>❓ Common Issues:</b>
• Order delays? Check your order status
• Payment problems? Contact support
• Need help? Use /help command

We appreciate your business! 🎮
"""
    await message.answer(contact_text, parse_mode=ParseMode.HTML, reply_markup=get_main_menu_keyboard())
