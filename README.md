# 🎮 Zyro Creatives & Gaming Center Bot

A production-ready Telegram bot for selling game top-ups, gift cards, and premium creative services. Built with **Python 3.13**, **aiogram 3.x**, **SQLite**, and **python-dotenv**.

Bot Handle: **[@ZyroCreativesGamingBot](https://t.me/ZyroCreativesGamingBot)**

## ✨ Features

### 🛍️ Product Management
- **Game Top-Ups**: PUBG, Free Fire, COD, eFootball, TikTok, Blood Strike, Delta Force, BIGO Live, Poppo Live
- **Gift Cards**: Roblox, Steam, Razer Gold, PlayStation USA, Apple iTunes USA
- **Premium Services**: GearUP Booster, Telegram Premium, Discord Nitro, Video Editing, Thumbnail Design, YouTube Branding

### 📋 Order Management
- FSM-based order flow: Product → Package → Player UID → Order Summary → Payment → Screenshot → Confirmation
- Order tracking and history
- Pending order status tracking

### 💳 Payment Processing
- Multiple payment methods: Credit Card, Bank Transfer, PayPal, Gift Cards
- Screenshot/Transaction ID verification
- Secure payment workflow

### 🎁 Coupon System
- Create and manage discount coupons
- Percentage and fixed amount discounts
- Usage limits and expiration dates

### 🔐 Admin Panel
- Dashboard with quick statistics
- Pending/Completed orders management
- Product and package management (add, edit, delete)
- Coupon management
- User management and statistics
- Broadcast messages to all users
- Revenue tracking and analytics

### 🗄️ Database
- SQLite database with automatic initialization
- Tables: Users, Products, Packages, Orders, Payments, Coupons, Admins
- Auto-seeding with default products on first run

### 📊 Logging
- Rotating file logs (5MB per file, max 5 backups)
- Console logging with info and above
- Detailed error tracking

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- pip or conda
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository_url>
   cd telegram_bot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   # On Windows
   .venv\Scripts\activate
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   # Edit .env file
   BOT_TOKEN=your_bot_token_here
   ADMIN_IDS=123456789,987654321
   DB_PATH=database/zyro.db
   ```

5. **Run the bot**
   ```bash
   python main.py
   ```

## 📁 Project Structure

```
telegram_bot/
├── config.py              # Configuration management
├── main.py                # Bot entry point
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── database/
│   ├── __init__.py
│   └── db.py             # SQLite database layer
├── handlers/
│   ├── __init__.py
│   ├── common.py         # /start, help, about, contact
│   ├── products.py       # Product browsing and ordering
│   └── admin.py          # Admin panel
├── keyboards/
│   ├── __init__.py
│   └── main_keyboards.py # All inline and reply keyboards
├── utils/
│   ├── __init__.py
│   ├── logger.py         # Logging configuration
│   └── states.py         # FSM states
├── assets/               # Images and media files
├── logs/                 # Application logs
└── README.md            # This file
```

## 🎯 Bot Commands

### User Commands
- `/start` - Start the bot and show welcome message
- `/help` - Show help and available commands
- `/orders` - View your orders
- `/contact` - Contact support information

### Admin Commands
- `/admin` - Open admin panel (admin only)

## 🔘 Main Menu Buttons

**User Menu:**
- 🛒 Products - Browse and purchase items
- 📦 My Orders - View your orders
- 🎁 Coupons - Apply coupon codes
- 💳 Payment - Payment methods info
- 📞 Contact Support - Contact information
- ℹ️ About - About Zyro

## 🤖 Admin Panel Features

### Dashboard
- Quick statistics (pending orders, completed orders, total revenue)
- Recent activity summary

### Orders Management
- View pending orders with details
- View completed orders history
- Track payment information

### Product Management
- View all products by category
- Add new products
- Add package variants with pricing
- Manage product descriptions

### Coupon Management
- Create discount coupons
- Set percentage or fixed amount discounts
- Set usage limits
- Set expiration dates
- View all coupons with usage stats

### User Management
- View total users and statistics
- Track user activity
- View new users this week

### Broadcasting
- Send messages to all users
- Track broadcast delivery status

### Statistics
- Total users and orders
- Revenue breakdown
- Order completion rate
- Average order value

## 🗄️ Database Schema

### Users Table
- `user_id` - Telegram user ID (PK)
- `username` - Telegram username
- `first_name` - First name
- `last_name` - Last name
- `created_at` - Account creation timestamp
- `updated_at` - Last update timestamp

### Products Table
- `product_id` - Product ID (PK)
- `name` - Product name
- `category` - game_topups, gift_cards, premium_services
- `description` - Product description
- `created_at` - Creation timestamp

### Packages Table
- `package_id` - Package ID (PK)
- `product_id` - Reference to product (FK)
- `name` - Package name (e.g., "100 UC")
- `price` - Price in USD
- `description` - Package description
- `created_at` - Creation timestamp

### Orders Table
- `order_id` - Order ID (PK)
- `user_id` - User ID (FK)
- `package_id` - Package ID (FK)
- `player_uid` - Player identifier/username
- `quantity` - Quantity ordered
- `total_price` - Final price after discounts
- `status` - pending, completed, cancelled
- `payment_method` - Payment method used
- `transaction_id` - Payment reference
- `screenshot_path` - Payment proof path
- `coupon_id` - Applied coupon (FK)
- `created_at` - Order creation timestamp
- `updated_at` - Last update timestamp

### Payments Table
- `payment_id` - Payment ID (PK)
- `order_id` - Order ID (FK)
- `user_id` - User ID (FK)
- `amount` - Payment amount
- `method` - Payment method
- `transaction_id` - Transaction reference
- `status` - pending, completed, failed
- `created_at` - Payment creation timestamp
- `updated_at` - Last update timestamp

### Coupons Table
- `coupon_id` - Coupon ID (PK)
- `code` - Coupon code (UNIQUE)
- `discount_percent` - Percentage discount
- `discount_amount` - Fixed amount discount
- `max_uses` - Maximum usage limit
- `used_count` - Current usage count
- `valid_from` - Validity start date
- `valid_until` - Validity end date
- `is_active` - Active status
- `created_at` - Creation timestamp

### Admins Table
- `admin_id` - Admin user ID (PK)
- `role` - Admin role type
- `created_at` - Creation timestamp

## 🔧 Configuration

### config.py
All configuration is managed through environment variables:

```python
BOT_TOKEN        # Telegram Bot Token
ADMIN_IDS        # Comma-separated admin user IDs
DB_PATH          # Path to SQLite database (default: database/zyro.db)
```

### Database Initialization
The database is automatically created and seeded on first run with:
- 23 default products across 3 categories
- 30+ package variants with pricing
- Ready-to-use admin system

## 🛡️ Security Features

✅ Input validation on all user inputs
✅ Admin ID verification for admin commands
✅ Secure password/token handling via environment variables
✅ SQLite injection protection via parameterized queries
✅ Async/await for non-blocking operations
✅ Error logging for audit trails
✅ FSM state management to prevent invalid workflows

## 📊 Logging

Logs are stored in `logs/bot.log` with:
- Rotating file handler (5MB per file, max 5 backups)
- Console output (INFO and above)
- Format: `timestamp - logger_name - level - message`
- Debug level file logging for detailed troubleshooting

## 🚀 Deployment

### Local Testing
```bash
python main.py
```

### Production Deployment
1. Use a process manager (systemd, supervisor, pm2)
2. Run in a virtual environment
3. Set up proper logging and monitoring
4. Use webhooks instead of polling (optional)
5. Back up the SQLite database regularly

### Example systemd service (Linux)
```ini
[Unit]
Description=Zyro Telegram Bot
After=network.target

[Service]
Type=simple
User=bot_user
WorkingDirectory=/path/to/telegram_bot
ExecStart=/path/to/telegram_bot/.venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## 📝 License

This project is created for Zyro Creatives & Gaming Center.

## 📞 Support

For issues, feature requests, or support:
- Email: support@zyrocreatives.com
- Telegram: @ZyroSupport

---

**Built with ❤️ using aiogram 3.x**
