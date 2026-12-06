from aiogram.types import (ReplyKeyboardMarkup,
                           InlineKeyboardButton,
                           InlineKeyboardMarkup,
                           KeyboardButton)




section = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Добавить трату", callback_data="add")],
        [InlineKeyboardButton(text="Удалить трату", callback_data="delete")],
        [InlineKeyboardButton(text="Показать траты", callback_data="show")],

    ]
)


exit = InlineKeyboardMarkup(    #контейнер, лог струутра клавиатуры
    inline_keyboard= [       #двовимірний масив рядків і кнопок
        [InlineKeyboardButton(text="Выйти", callback_data="exit")]
    ]
)



def getYearsButton(years: list):
    yearsButton = [
        [InlineKeyboardButton(text=f"{year}", callback_data=f"year:{year}")]
        for year in years
    ]
    yearsButton.append([InlineKeyboardButton(text="Отменить", callback_data="exit")])
    return InlineKeyboardMarkup(inline_keyboard=yearsButton)


def getMonths():
    monthsButton = []
    row = []
    for num, name in months.items():
        row.append(InlineKeyboardButton(text=name, callback_data=f"month:{num}"))
        if len(row) == 3:
            monthsButton.append(row)
            row = []
    if row:
        monthsButton.append(row)


    monthsButton.append([InlineKeyboardButton(text="Отменить", callback_data="exit")])
    return InlineKeyboardMarkup(inline_keyboard=monthsButton)