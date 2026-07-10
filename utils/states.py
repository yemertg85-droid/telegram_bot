from aiogram.fsm.state import State, StatesGroup


class OrderStates(StatesGroup):
    """FSM states for the ordering flow."""

    choosing_category = State()
    choosing_product = State()
    choosing_package = State()
    entering_player_uid = State()
    confirming_order = State()
    choosing_payment_method = State()
    uploading_screenshot = State()
    entering_transaction_id = State()


class AdminStates(StatesGroup):
    """FSM states for admin panel."""

    main_menu = State()
    managing_products = State()
    adding_product = State()
    adding_package = State()
    managing_coupons = State()
    adding_coupon = State()
    managing_orders = State()
    managing_users = State()
    broadcasting = State()
    entering_broadcast_message = State()


class CouponStates(StatesGroup):
    """FSM states for coupon application."""

    applying_coupon = State()
    entering_coupon_code = State()
