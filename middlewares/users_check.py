import asyncio
from aiogram import types, Dispatcher
from aiogram.dispatcher import DEFAULT_RATE_LIMIT
from aiogram.dispatcher.handler import CancelHandler, current_handler
from aiogram.dispatcher.middlewares import BaseMiddleware
from loader import bot, Database
from keyboards.inline.key import userkeyboard

async def check_channel(user_id):
    check = await Database.get_settings('channels')
    if isinstance(check, dict):
        name, value = check['name'], check['value']
        if value == 'True':
            keyboard = types.InlineKeyboardMarkup()
            channels = await Database.get_all_channels()
            checking = False
            for channel in channels:
                try:
                    channel_info = await bot.get_chat(channel['channel_id'])
                    _ = ['creator', 'administrator', 'member']
                    status = await bot.get_chat_member(channel_info.id, user_id)

                except Exception as e:
                    continue
                if status.status not in _:
                    keyboard.add(types.InlineKeyboardButton(text=f'{channel_info.title}', url=f'{channel_info.invite_link}'))
                    checking = True
            if checking:
                button = "A'zolikni tasdiqlash 🔅"
                keyboard.add(types.InlineKeyboardButton(text=button, callback_data='check_channel'))
                text = "<b>Assalomu alekum {fullname}, ko'rsatilgan kanallarga obuna bo'lib, tasdiqlash tugmasini bosing</b>"
                return text, keyboard
            else:
                return False
    return False

class UserCheckMiddleware(BaseMiddleware):
    def __init__(self, limit=DEFAULT_RATE_LIMIT, key_prefix='antiflood_'):
        self.rate_limit = limit
        self.prefix = key_prefix
        super(UserCheckMiddleware, self).__init__()

    async def on_process_message(self, message: types.Message, data: dict):
        chat_type = message.chat.type
        if chat_type == 'private':
            check_user = await Database.check_user_exists(message.from_user.id)
            if check_user:
                user_status = check_user.get('status')
                if user_status == 'passive':
                    await Database.update_user(user_id=message.from_user.id, status='active')
            else:
                await Database.new_user(message.from_user.id)
                check = await Database.get_settings('channels')
                if isinstance(check, dict):
                    name, value = check['name'], check['value']
                    if value == 'True':
                        check = await check_channel(message.from_user.id)
                        if check:
                            text, keyboard = check
                            await message.answer(text=text.format(fullname=message.from_user.full_name), reply_markup=keyboard)
                            raise CancelHandler()
                text = "Tanlang:"
                await bot.send_message(message.from_user.id, text=text, reply_markup=await userkeyboard.signals())
                raise CancelHandler()

            check = await Database.get_settings('channels')
            if isinstance(check, dict):
                name, value = check['name'], check['value']
                if value == 'True':
                    check = await check_channel(message.from_user.id)
                    if check:
                        text, keyboard = check
                        await message.answer(text=text.format(fullname=message.from_user.full_name), reply_markup=keyboard)
                        raise CancelHandler()

        elif chat_type in ['supergroup', 'group']:
            check_group = await Database.check_group_exists(message.chat.id)
            if not check_group:
                await Database.new_group(message.chat.id)

    async def on_process_callback_query(self, call: types.CallbackQuery, data: dict):
        chat_type = call.message.chat.type
        if chat_type == 'private':
            check = await Database.get_settings('channels')
            if isinstance(check, dict):
                name, value = check['name'], check['value']
                if value == 'True':
                    check = await check_channel(call.from_user.id)
                    if check:
                        text, keyboard = check
                        await call.message.answer(text=text.format(fullname=call.from_user.full_name), reply_markup=keyboard)
                        raise CancelHandler()
