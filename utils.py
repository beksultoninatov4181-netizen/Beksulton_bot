from datetime import date, datetime


def today_str() -> str:
    return date.today().isoformat()


def current_year_month() -> str:
    return date.today().strftime("%Y-%m")


def parse_amount(text: str):
    """Foydalanuvchi kiritgan summani tozalab, floatga o'giradi. Xato bo'lsa None qaytaradi."""
    try:
        cleaned = text.replace(" ", "").replace(",", "").replace("'", "")
        value = float(cleaned)
        if value <= 0:
            return None
        return value
    except (ValueError, AttributeError):
        return None


def parse_date(text: str):
    """YYYY-MM-DD yoki DD.MM.YYYY formatlarini qabul qiladi."""
    text = text.strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def format_money(amount: float) -> str:
    return f"{amount:,.0f}".replace(",", " ")
