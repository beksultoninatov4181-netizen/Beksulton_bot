"""
Botni faqat bitta (egasi) Telegram foydalanuvchisiga xizmat qilishini ta'minlaydi.
config.py da ALLOWED_USER_ID = 0 bo'lsa - birinchi /start bosgan odam avtomatik
bot egasi sifatida belgilanadi va shu ID keyingi safar tekshiriladi (runtime state).
"""
import config

_owner_id_cache = {"id": config.ALLOWED_USER_ID}


def get_owner_id() -> int:
    return _owner_id_cache["id"]


def set_owner_id(telegram_id: int):
    _owner_id_cache["id"] = telegram_id


def is_allowed(telegram_id: int) -> bool:
    owner = get_owner_id()
    if owner == 0:
        # hali egasi belgilanmagan - birinchi bo'lib yozgan odam ega bo'ladi
        set_owner_id(telegram_id)
        return True
    return telegram_id == owner
