from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Get main menu keyboard."""
    builder = ReplyKeyboardBuilder()
    builder.button(text="🛒 Products")
    builder.button(text="📦 My Orders")
    builder.button(text="🎁 Coupons")
    builder.button(text="💳 Payment")
    builder.button(text="📞 Contact Support")
    builder.button(text="ℹ️ About")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_products_menu_keyboard() -> InlineKeyboardMarkup:
    """Get products category menu."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🎮 Game Top-Ups", callback_data="product_category:game_topups")
    builder.button(text="🎁 Gift Cards", callback_data="product_category:gift_cards")
    builder.button(text="👑 Premium Services", callback_data="product_category:premium_services")
    builder.button(text="⬅️ Back", callback_data="back_to_main_menu")
    builder.adjust(1)
    return builder.as_markup()


def get_game_topups_menu_keyboard() -> InlineKeyboardMarkup:
    """Get game top-ups subcategory menu."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🎮 PUBG", callback_data="product:1")
    builder.button(text="🔥 Free Fire (LATAM)", callback_data="product:2")
    builder.button(text="🔥 Free Fire (MENA)", callback_data="product:3")
    builder.button(text="🎖️ Free Fire Membership", callback_data="product:4")
    builder.button(text="💀 Call of Duty", callback_data="product:5")
    builder.button(text="⚽ eFootball", callback_data="product:6")
    builder.button(text="🎵 TikTok", callback_data="product:7")
    builder.button(text="🩸 Blood Strike", callback_data="product:8")
    builder.button(text="🎯 Delta Force", callback_data="product:9")
    builder.button(text="💎 BIGO Live", callback_data="product:10")
    builder.button(text="✨ Poppo Live", callback_data="product:11")
    builder.button(text="⬅️ Back", callback_data="back_to_products")
    builder.adjust(1)
    return builder.as_markup()


def get_gift_cards_menu_keyboard() -> InlineKeyboardMarkup:
    """Get gift cards menu."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🟥 Roblox", callback_data="product:12")
    builder.button(text="🎮 Steam", callback_data="product:13")
    builder.button(text="⚡ Razer Gold", callback_data="product:14")
    builder.button(text="🎮 PlayStation USA", callback_data="product:15")
    builder.button(text="🍎 Apple iTunes USA", callback_data="product:16")
    builder.button(text="⬅️ Back", callback_data="back_to_products")
    builder.adjust(1)
    return builder.as_markup()


def get_premium_services_menu_keyboard() -> InlineKeyboardMarkup:
    """Get premium services menu."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🚀 GearUP Booster", callback_data="product:17")
    builder.button(text="📱 Telegram Premium", callback_data="product:18")
    builder.button(text="🤖 Discord Nitro", callback_data="product:19")
    builder.button(text="🎨 Premium Asset Pack", callback_data="product:20")
    builder.button(text="🎬 Video Editing", callback_data="product:21")
    builder.button(text="🖼️ Thumbnail Design", callback_data="product:22")
    builder.button(text="📹 YouTube Branding", callback_data="product:23")
    builder.button(text="⬅️ Back", callback_data="back_to_products")
    builder.adjust(1)
    return builder.as_markup()


def get_packages_keyboard(packages: list) -> InlineKeyboardMarkup:
    """Get packages selection keyboard."""
    builder = InlineKeyboardBuilder()
    for package in packages:
        builder.button(
            text=f"💰 {package['name']} - ${package['price']:.2f}",
            callback_data=f"package:{package['package_id']}",
        )
    builder.button(text="⬅️ Back", callback_data="back_to_products")
    builder.adjust(1)
    return builder.as_markup()


def get_order_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Get order confirmation keyboard."""
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Confirm Order", callback_data="confirm_order")
    builder.button(text="❌ Cancel", callback_data="cancel_order")
    builder.adjust(1)
    return builder.as_markup()


def get_payment_method_keyboard() -> InlineKeyboardMarkup:
    """Get payment method selection keyboard."""
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 Credit Card", callback_data="payment_method:credit_card")
    builder.button(text="🏦 Bank Transfer", callback_data="payment_method:bank_transfer")
    builder.button(text="📱 PayPal", callback_data="payment_method:paypal")
    builder.button(text="🎮 Gift Card", callback_data="payment_method:gift_card")
    builder.button(text="⬅️ Back", callback_data="cancel_order")
    builder.adjust(1)
    return builder.as_markup()


def get_skip_keyboard() -> ReplyKeyboardMarkup:
    """Get keyboard with skip button."""
    builder = ReplyKeyboardBuilder()
    builder.button(text="⏭️ Skip")
    return builder.as_markup(resize_keyboard=True)


def get_remove_keyboard() -> ReplyKeyboardRemove:
    """Get keyboard removal."""
    return ReplyKeyboardRemove()
