import sqlite3
from datetime import datetime, date
from contextlib import contextmanager

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,
    name TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS incomes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('salary','firm')),
    firm_name TEXT,
    amount REAL NOT NULL,
    income_date TEXT NOT NULL,
    note TEXT
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    note TEXT,
    expense_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS credits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    total_amount REAL NOT NULL,
    monthly_payment REAL NOT NULL,
    start_date TEXT NOT NULL,
    months INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS credit_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    credit_id INTEGER NOT NULL,
    due_date TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    reminder_sent INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (credit_id) REFERENCES credits(id)
);

CREATE TABLE IF NOT EXISTS counterparties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('debtor','creditor')),
    monthly_amount REAL NOT NULL,
    note TEXT,
    status TEXT NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS counterparty_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    counterparty_id INTEGER NOT NULL,
    period TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'unpaid',
    due_date TEXT,
    payment_date TEXT,
    reminder_sent INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (counterparty_id) REFERENCES counterparties(id)
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    file_id TEXT NOT NULL,
    file_type TEXT NOT NULL,
    uploaded_at TEXT NOT NULL
);
"""


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA)


# ---------- USERS ----------

def get_or_create_user(telegram_id: int, name: str) -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id FROM users WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        if row:
            return row["id"]
        cur = conn.execute(
            "INSERT INTO users (telegram_id, name, created_at) VALUES (?, ?, ?)",
            (telegram_id, name, datetime.now().isoformat()),
        )
        return cur.lastrowid


# ---------- INCOMES ----------

def add_income(user_id, source_type, firm_name, amount, income_date, note):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO incomes (user_id, source_type, firm_name, amount, income_date, note) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, source_type, firm_name, amount, income_date, note),
        )


def get_incomes_for_month(user_id, year_month: str):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM incomes WHERE user_id = ? AND income_date LIKE ? ORDER BY income_date",
            (user_id, f"{year_month}%"),
        ).fetchall()


def sum_incomes_for_month(user_id, year_month: str) -> float:
    rows = get_incomes_for_month(user_id, year_month)
    return sum(r["amount"] for r in rows)


# ---------- EXPENSES ----------

def add_expense(user_id, amount, category, note, expense_date):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO expenses (user_id, amount, category, note, expense_date) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, note, expense_date),
        )


def get_expenses_for_period(user_id, date_from: str, date_to: str):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM expenses WHERE user_id = ? AND expense_date BETWEEN ? AND ? "
            "ORDER BY expense_date DESC",
            (user_id, date_from, date_to),
        ).fetchall()


def sum_expenses_for_month(user_id, year_month: str) -> float:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(amount),0) as total FROM expenses "
            "WHERE user_id = ? AND expense_date LIKE ?",
            (user_id, f"{year_month}%"),
        ).fetchone()
        return row["total"]


def expenses_by_category_for_month(user_id, year_month: str):
    with get_conn() as conn:
        return conn.execute(
            "SELECT category, COALESCE(SUM(amount),0) as total FROM expenses "
            "WHERE user_id = ? AND expense_date LIKE ? GROUP BY category ORDER BY total DESC",
            (user_id, f"{year_month}%"),
        ).fetchall()


def delete_expense(expense_id, user_id):
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM expenses WHERE id = ? AND user_id = ?", (expense_id, user_id)
        )


# ---------- CREDITS ----------

def add_credit(user_id, name, total_amount, monthly_payment, start_date, months) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO credits (user_id, name, total_amount, monthly_payment, start_date, months) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, name, total_amount, monthly_payment, start_date, months),
        )
        credit_id = cur.lastrowid

        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        for i in range(months):
            month = start.month - 1 + i
            year = start.year + month // 12
            month = month % 12 + 1
            day = min(start.day, 28)
            due = date(year, month, day)
            conn.execute(
                "INSERT INTO credit_payments (credit_id, due_date, amount) VALUES (?, ?, ?)",
                (credit_id, due.isoformat(), monthly_payment),
            )
        return credit_id


def get_active_credits(user_id):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM credits WHERE user_id = ? AND status = 'active'", (user_id,)
        ).fetchall()


def get_credit_payments(credit_id):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM credit_payments WHERE credit_id = ? ORDER BY due_date",
            (credit_id,),
        ).fetchall()


def get_remaining_debt(credit_id) -> float:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(amount),0) as total FROM credit_payments "
            "WHERE credit_id = ? AND status = 'pending'",
            (credit_id,),
        ).fetchone()
        return row["total"]


def mark_credit_payment_paid(payment_id):
    with get_conn() as conn:
        conn.execute(
            "UPDATE credit_payments SET status = 'paid' WHERE id = ?", (payment_id,)
        )


def get_upcoming_credit_payments(user_id, days_ahead: int):
    today = date.today()
    limit = today.fromordinal(today.toordinal() + days_ahead)
    with get_conn() as conn:
        return conn.execute(
            "SELECT cp.*, c.name as credit_name FROM credit_payments cp "
            "JOIN credits c ON cp.credit_id = c.id "
            "WHERE c.user_id = ? AND cp.status = 'pending' AND cp.due_date BETWEEN ? AND ?",
            (user_id, today.isoformat(), limit.isoformat()),
        ).fetchall()


def get_all_pending_credit_reminders(days_before: int):
    """Barcha foydalanuvchilar uchun bugundan N kun keyingi to'lovlarni topadi (scheduler uchun)."""
    target = date.today().fromordinal(date.today().toordinal() + days_before)
    with get_conn() as conn:
        return conn.execute(
            "SELECT cp.*, c.name as credit_name, c.user_id, u.telegram_id FROM credit_payments cp "
            "JOIN credits c ON cp.credit_id = c.id "
            "JOIN users u ON c.user_id = u.id "
            "WHERE cp.status = 'pending' AND cp.due_date = ? AND cp.reminder_sent = 0",
            (target.isoformat(),),
        ).fetchall()


def mark_credit_reminder_sent(payment_id):
    with get_conn() as conn:
        conn.execute(
            "UPDATE credit_payments SET reminder_sent = 1 WHERE id = ?", (payment_id,)
        )


# ---------- COUNTERPARTIES (Debitor / Kreditor) ----------

def add_counterparty(user_id, name, type_, monthly_amount, note) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO counterparties (user_id, name, type, monthly_amount, note) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, name, type_, monthly_amount, note),
        )
        return cur.lastrowid


def get_counterparties(user_id, type_=None):
    with get_conn() as conn:
        if type_:
            return conn.execute(
                "SELECT * FROM counterparties WHERE user_id = ? AND type = ? AND status='active'",
                (user_id, type_),
            ).fetchall()
        return conn.execute(
            "SELECT * FROM counterparties WHERE user_id = ? AND status='active'", (user_id,)
        ).fetchall()


def add_counterparty_payment(counterparty_id, period, amount, due_date):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO counterparty_payments (counterparty_id, period, amount, due_date) "
            "VALUES (?, ?, ?, ?)",
            (counterparty_id, period, amount, due_date),
        )


def mark_counterparty_payment(payment_id, status, payment_date=None):
    with get_conn() as conn:
        conn.execute(
            "UPDATE counterparty_payments SET status = ?, payment_date = ? WHERE id = ?",
            (status, payment_date, payment_id),
        )


def get_counterparty_balance(counterparty_id) -> float:
    """Unpaid summalar yig'indisi (qarz qoldig'i)."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(amount),0) as total FROM counterparty_payments "
            "WHERE counterparty_id = ? AND status = 'unpaid'",
            (counterparty_id,),
        ).fetchone()
        return row["total"]


def get_unpaid_counterparty_payments(counterparty_id):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM counterparty_payments WHERE counterparty_id = ? AND status='unpaid' "
            "ORDER BY period",
            (counterparty_id,),
        ).fetchall()


def total_debtor_creditor_balance(user_id):
    """(jami debitorlik, jami kreditorlik) qaytaradi."""
    with get_conn() as conn:
        debtor = conn.execute(
            "SELECT COALESCE(SUM(cpay.amount),0) as total FROM counterparty_payments cpay "
            "JOIN counterparties c ON cpay.counterparty_id = c.id "
            "WHERE c.user_id = ? AND c.type = 'debtor' AND cpay.status = 'unpaid'",
            (user_id,),
        ).fetchone()["total"]
        creditor = conn.execute(
            "SELECT COALESCE(SUM(cpay.amount),0) as total FROM counterparty_payments cpay "
            "JOIN counterparties c ON cpay.counterparty_id = c.id "
            "WHERE c.user_id = ? AND c.type = 'creditor' AND cpay.status = 'unpaid'",
            (user_id,),
        ).fetchone()["total"]
        return debtor, creditor


# ---------- DOCUMENTS ----------

def add_document(user_id, name, file_id, file_type):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO documents (user_id, name, file_id, file_type, uploaded_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, name, file_id, file_type, datetime.now().isoformat()),
        )


def find_documents(user_id, name_query: str):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM documents WHERE user_id = ? AND name LIKE ? ORDER BY uploaded_at DESC",
            (user_id, f"%{name_query}%"),
        ).fetchall()


def list_documents(user_id):
    with get_conn() as conn:
        return conn.execute(
            "SELECT DISTINCT name FROM documents WHERE user_id = ? ORDER BY name", (user_id,)
        ).fetchall()


def delete_document(document_id, user_id):
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM documents WHERE id = ? AND user_id = ?", (document_id, user_id)
        )
