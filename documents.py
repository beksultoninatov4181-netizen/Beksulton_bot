from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from access import is_allowed
from keyboards import main_menu, documents_menu_kb, cancel_kb
from states import DocumentStates

router = Router()


@router.message(F.text == "📁 Hujjatlarim")
async def documents_menu(message: Message):
    if not is_allowed(message.from_user.id):
        return
    await message.answer(
        "📁 Hujjatlar bo'limi.\n\n"
        "Menga pasport yoki boshqa hujjat rasm/fayl ko'rinishida yuboring — "
        "men uni nom bilan saqlab qo'yaman. Keyin shu nomni yozsangiz, darhol topib beraman.",
        reply_markup=documents_menu_kb(),
    )


# Foydalanuvchi rasm yoki fayl (pasport skani va h.k.) yuborganda
@router.message(F.photo)
async def receive_photo(message: Message, state: FSMContext):
    if not is_allowed(message.from_user.id):
        return
    file_id = message.photo[-1].file_id
    await state.update_data(file_id=file_id, file_type="photo")
    await state.set_state(DocumentStates.waiting_for_name)
    await message.answer("Bu hujjatga qanday nom berasiz? (masalan: \"Pasport\")", reply_markup=cancel_kb())


@router.message(F.document)
async def receive_document(message: Message, state: FSMContext):
    if not is_allowed(message.from_user.id):
        return
    file_id = message.document.file_id
    await state.update_data(file_id=file_id, file_type="document")
    await state.set_state(DocumentStates.waiting_for_name)
    await message.answer("Bu hujjatga qanday nom berasiz? (masalan: \"Pasport\")", reply_markup=cancel_kb())


@router.message(DocumentStates.waiting_for_name)
async def save_document_name(message: Message, state: FSMContext):
    name = message.text.strip()
    data = await state.get_data()

    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    db.add_document(user_id, name, data["file_id"], data["file_type"])
    await state.clear()
    await message.answer(f"✅ Saqlandi! Endi \"{name}\" deb yozsangiz, shu hujjatni topib beraman.",
                          reply_markup=main_menu())


@router.callback_query(F.data == "doc_list")
async def doc_list(callback: CallbackQuery):
    user_id = db.get_or_create_user(callback.from_user.id, callback.from_user.full_name)
    rows = db.list_documents(user_id)
    await callback.message.delete()

    if not rows:
        await callback.message.answer("Hali hujjat saqlanmagan.", reply_markup=main_menu())
    else:
        names = "\n".join(f"• {r['name']}" for r in rows)
        await callback.message.answer(f"📁 Saqlangan hujjatlar:\n\n{names}", reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data == "doc_search")
async def doc_search_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(DocumentStates.waiting_for_search_query)
    await callback.message.delete()
    await callback.message.answer("Qidirilayotgan hujjat nomini yozing:", reply_markup=cancel_kb())
    await callback.answer()


@router.message(DocumentStates.waiting_for_search_query)
async def doc_search_result(message: Message, state: FSMContext):
    await state.clear()
    await send_matching_documents(message)


# Foydalanuvchi oddiy matn yozganda (masalan "Pasport"), agar mos hujjat topilsa yuboradi.
# Bu handler eng oxirida ro'yxatga olinishi kerak (main.py da), aks holda boshqa matn
# handlerlarini "ushlab qolishi" mumkin.
async def send_matching_documents(message: Message):
    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    query = message.text.strip()
    rows = db.find_documents(user_id, query)

    if not rows:
        return False

    for r in rows:
        caption = f"📄 {r['name']}"
        if r["file_type"] == "photo":
            await message.answer_photo(r["file_id"], caption=caption)
        else:
            await message.answer_document(r["file_id"], caption=caption)
    return True


@router.message(F.text)
async def fallback_text_search(message: Message):
    """Agar matn hech qanday buyruq/menyu bilan mos kelmasa, hujjat nomi bo'lishi mumkinligini tekshiradi."""
    if not is_allowed(message.from_user.id):
        return
    found = await send_matching_documents(message)
    if not found:
        await message.answer(
            "Tushunmadim 🤔 Asosiy menyudan bo'lim tanlang yoki saqlangan hujjat nomini yozing.",
            reply_markup=main_menu(),
        )
