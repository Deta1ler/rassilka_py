from aiogram import Router, F
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import StateFilter
from .kb import get_confirm_button_keyboard, added_keyboards
from .states import Steps
from aiogram import Bot
from rassilka.request import Request
from .sender_list import SenderList


from aiogram.types import (ReplyKeyboardMarkup,
                           InlineKeyboardButton,
                           InlineKeyboardMarkup,
                           KeyboardButton)





router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(text=f"""Привет, {message.from_user.first_name})!
    это бот болванка с нужными импортами. """)



@router.message(Command(commands="sender")) 
async def get_sender(message: Message, command: CommandObject, state: FSMContext):
    if not command.args:
        await message.answer("Для создания кампании для рассылки веди команду /sender и имя рассылки")
        return
    await message.answer(f"Приступаем создавать кампанию для рассылки. Имя кампании -{command.args}\nОтправь мне соообщение которое будет как рекламное")
    await state.update_data(name_camp=command.args)
    await state.set_state(Steps.get_message)


@router.message(Steps.get_message)
async def get_message(message: Message, state: FSMContext):
    await message.answer(f"Ок, я запомнил сообщение которое ты хочешь разослать.\n Кнопку будем добавлять?,", reply_markup=get_confirm_button_keyboard())
    await state.update_data(message_id = message.message_id, chat_id= message.from_user.id)
    await state.set_state(Steps.q_button)

@router.callback_query(F.data == "add_button")  #вот тут прикольно можна посмотреть на преимущество маг фильтра F и его альтернативу Использование if
async def q_button(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(f"Отправь текст для кнопки.", reply_markup=None)
    await state.set_state(Steps.get_text_button)
    await callback.answer()

@router.callback_query(F.data == "no_button")  #вот тут прикольно можна посмотреть на преимущество маг фильтра F и его альтернативу Использование if
async def q_button(callback: CallbackQuery, state: FSMContext, bot: Bot):
    await callback.message.edit_reply_markup(reply_markup=None)
    data = await state.get_data()
    message_id = int(data.get('message_id'))
    chat_id = int(data.get('chat_id'))
    await confirm(callback.message, bot, message_id, chat_id)
    await callback.answer()


@router.message(Steps.get_text_button)
async def get_message(message: Message, state: FSMContext):
    await state.update_data(text_button=message.text)
    await message.answer(f"Теперь отправь ссылку")
    await state.set_state(Steps.get_url_button)

@router.message(Steps.get_url_button)
async def get_url_button(message: Message, bot: Bot, state: FSMContext):
    await state.update_data(url_button=message.text)
    keyboard = await added_keyboards(message, state)
    data = await state.get_data()
    message_id = int(data.get('message_id'))
    chat_id = int(data.get('chat_id'))
    await confirm(message, bot, message_id, chat_id, keyboard)




async def confirm(message: Message, bot: Bot,  message_id: int, chat_id: int, reply_markup: InlineKeyboardMarkup=None):
    await bot.copy_message(chat_id, chat_id, message_id, reply_markup=reply_markup)
    await message.answer(f"Вот сообщение которое будет отправлено. Потверди.",
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                             [
                                 InlineKeyboardButton(
                                     text="Потвердить",
                                     callback_data="confirm_sender"
                                 )
                             ], 
                             [
                                 InlineKeyboardButton(
                                     text="Отменить",
                                     callback_data="cancel_sender"
                                 )
                             ]
                         ]))

#@router.callback_query(F.data == "confirm_sender")
#async def sender_decide(callback: CallbackQuery, bot: Bot, state: FSMContext, request: Request):
#    data = await state.get_data()
#    message_id = data.get('message_id')
#    chat_id = data.get('chat_id')
#    text_button = data.get('text_button')
#    url_button = data.get('text_button')
#    name_camp = data.get('name_camp')
#
#    if callback.data == 'confirm_sender':
#        print("1")
#        await callback.message.edit_text(f"Начинаю рассылку", reply_markup=None)
#
#        if  not await request.check_table(name_camp):
#            await request.create_users_table(name_camp)
#        await callback.message.answer(f"Успешно разослали рекламное сообщение")
#    elif callback.data == 'cancel_sender':
#        await callback.message.edit_text(f"Отменил рассылку", reply_markup=None)
#
#    await state.clear


@router.callback_query(F.data.in_({"confirm_sender", "cancel_sender"}))
async def sender_decide(
    callback: CallbackQuery,
    state: FSMContext,
    request: Request,
    senderlist: SenderList
) -> None:
    await callback.answer()

    data = await state.get_data()
    message_id = data.get('message_id')
    chat_id = data.get('chat_id')
    text_button = data.get('text_button')
    url_button = data.get('url_button')
    name_camp = data.get("name_camp")

    if callback.data == "confirm_sender":
        print("1")

        if not name_camp:
            await callback.message.edit_text(
                "Не найдено название кампании в состоянии.",
                reply_markup=None,
            )
            await state.clear()
            return

        if not await request.check_table(name_camp):
            await request.create_table(name_camp)
            await request.seed_test_user(name_camp)

        await callback.message.edit_text(
            f"Начинаю рассылку. Таблица `{name_camp}` готова.",
            reply_markup=None,
        )
        # Здесь дальше пойдёт сама отправка сообщения пользователям
        count = await senderlist.broadcaster(name_camp, chat_id, message_id, text_button, url_button)
        await callback.message.answer(f"Успешно разослали рекламное сообщение")
        #await request.delete_table(name_camp)
    elif callback.data == "cancel_sender":
        await callback.message.edit_text(
            "Отменил рассылку.",
            reply_markup=None,
        )

    await state.clear()