from aiogram import Dispatcher

from loader import dp
from .users_check import UserCheckMiddleware

if __name__ == "middlewares":
    dp.middleware.setup(UserCheckMiddleware())