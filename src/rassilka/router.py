from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import StateFilter
from . import kb





router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(text=f"""Привет, {message.from_user.first_name})!
    это бот болванка с нужными импортами. """)

