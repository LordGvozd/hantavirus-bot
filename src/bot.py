import asyncio
from typing import Awaitable
from aiogram import Dispatcher, Bot
from aiogram.filters.command import Command, CommandStart
from aiogram.types import Message
from aiogram.client.session.aiohttp import AiohttpSession

from config import BOT_TOKEN
import config
from data_getter import get_virus_data
from storage import UserStorage, UserStruct, VirusDataStorage


bot = Bot(BOT_TOKEN, session=AiohttpSession(proxy="socks5://127.0.0.1:2080"))
dp = Dispatcher()

user_storage = UserStorage(file_path=config.USERS_FILE)
virus_storage = VirusDataStorage(file_path=config.VIRUS_FILE)

@dp.message(Command("start"))
async def cmd_start(msg: Message) -> None:
    print("cmd start")
    users = await user_storage.get_all_users()

    if msg.from_user is None:
        print(msg)
        return
    
    tg_id = msg.from_user.id

    if tg_id in [u.tg_id for u in users]:
        await msg.answer("Вы уже подписаны!")    
        return 
    
    await user_storage.add_user(UserStruct(tg_id=tg_id, is_admin=False))

    admins = await user_storage.get_admins()
    
    broadcast_tasks: list[Awaitable] = []
    for admin in admins:
        broadcast_tasks.append(bot.send_message(text=f"Зарегстирован новый пользователь!\nID: {tg_id}\nFULLNAME: {msg.from_user.full_name}", chat_id=admin.tg_id))
        
    if broadcast_tasks:
        await asyncio.gather(*broadcast_tasks)

    await msg.answer("Вы подписанны!")

async def broadcast_updates():
    users = await user_storage.get_all_users()
    old_virus_data = await virus_storage.get_last_virus_data()
    new_virus_data = await get_virus_data()

    
    text = ""
    
    if old_virus_data.cases != new_virus_data.cases:
        text += f"Новых случаев: {new_virus_data.cases - old_virus_data.cases} ({new_virus_data.cases})\n"
    if old_virus_data.deaths != new_virus_data.deaths:
        text += f"Новых смертей: {new_virus_data.deaths - old_virus_data.deaths} ({new_virus_data.deaths})\n"
    if old_virus_data.countries != new_virus_data.countries:
        text += f"Новых стран: {new_virus_data.countries - old_virus_data.countries} ({new_virus_data.countries})"

    if not text:
        return

    broadcast_tasks = []
    for user in users:
        broadcast_tasks.append(bot.send_message(user.tg_id, text))

    await asyncio.gather(*broadcast_tasks)
    await virus_storage.update_virus_data(new_virus_data)


    

async def run_bot():
    await dp.start_polling(bot)
    
    
    


    

