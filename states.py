from aiogram.fsm.state import State, StatesGroup


class IncomeStates(StatesGroup):
    choosing_type = State()
    entering_firm_name = State()
    entering_amount = State()
    entering_note = State()


class ExpenseStates(StatesGroup):
    entering_amount = State()
    choosing_category = State()
    entering_note = State()


class CreditStates(StatesGroup):
    entering_name = State()
    entering_total = State()
    entering_monthly = State()
    entering_start_date = State()
    entering_months = State()


class CounterpartyStates(StatesGroup):
    entering_name = State()
    entering_monthly_amount = State()
    entering_note = State()


class DocumentStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_search_query = State()
