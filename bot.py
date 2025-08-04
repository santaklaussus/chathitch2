from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes,CallbackQueryHandler
import os
from dotenv import load_dotenv
# from llm import HistoryCreater
import json
import re
from transformers import pipeline
from llm import ChronologyAnalyzer
from telegram.ext import CommandHandler
import torch
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers import pipeline
from llm import PhotoAnalyzer, MainBot
import os 
from dotenv import load_dotenv 
import base64
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from datetime import datetime, timedelta
import calendar
from llm import ContextWriter, PsychoAnalyzer
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

from datetime import datetime

def is_valid_date(text: str) -> bool:
    try:
        datetime.strptime(text, "%d/%m/%Y")
        return True
    except ValueError:
        return False

photo_analyzer = PhotoAnalyzer()

context_writer = ContextWriter()

psycho_analysis = PsychoAnalyzer()

mainbot = MainBot()

chronology_analyzer = ChronologyAnalyzer()
load_dotenv()
TELEGRAM_API = os.getenv("TELEGRAM_BOT_API")





def clear_user_flags(context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Удаляет из context.user_data все ключи, кроме 'phone_number' и 'is_logged'.
    """
    keys_to_keep = {"phone_number", "is_logged"}
    for key in list(context.user_data.keys()):
        if key not in keys_to_keep:
            context.user_data.pop(key, None)




async def handle_date(update:Update, context:ContextTypes.DEFAULT_TYPE):
    context.user_data["date"] = update.message.text 
    context.user_data["waiting_for_context"] = True
    await update.message.reply_text("Напишите контекст того что случилось")
    














async def handle_number(update:Update, context:ContextTypes.DEFAULT_TYPE):
    phone_number = update.message.text
    context.user_data["phone_number"] = phone_number
    with open("users.json",'r', encoding='utf8') as file:
        users = json.load(file)
    number_exists = False
    for user in users:
        if user["phone_number"] == phone_number:
            await update.message.reply_text("Данный номер уже существует!Введите другой!")
            number_exists = True
            context.user_data["registering_number"] = True 
            return
        
    if number_exists == False:
        context.user_data["registering_password"]  = True  
        await update.message.reply_text("Номер успешно записан!Теперь напишите пароль")

async def handle_password(update:Update, context:ContextTypes.DEFAULT_TYPE):
    password = update.message.text 
    phone_number = context.user_data.get("phone_number")
    new_user = {
        "phone_number":phone_number,
        "password":password
    }
    with open("users.json",'r', encoding='utf8') as file:
        users = json.load(file)
    
    users.append(new_user)
    
    with open("./users.json",'w', encoding='utf8') as file:
        json.dump(users, file, ensure_ascii=False, indent=2)
    
    await update.message.reply_text("Успешная регистрация!Введите /login для того чтобы войти в свой аккаунт")


async def handle_login_phone_number(update:Update, context:ContextTypes.DEFAULT_TYPE):
    phone_number = update.message.text 
    context.user_data["phone_number"] = phone_number 
    exists = False
    with open("./users.json","r", encoding='utf8') as file:
        users = json.load(file)
    for user in users:
        if user["phone_number"] == phone_number:
            await update.message.reply_text("Номер найден!Теперь введите пароль")
            context.user_data["login_password"] = True
            exists = True
            return
    if not exists:
        await update.message.reply_text("Нет номера, введите другой!")
        context.user_data["login_phone_number"] = True 
        return



async def handle_login_password(update:Update, context:ContextTypes.DEFAULT_TYPE):
    password = update.message.text 
    kb = [
        [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
    ]
    markup = InlineKeyboardMarkup(kb)
    with open("./users.json","r",encoding='utf8') as file:
        users = json.load(file)
    correct_password = False
    for user in users:
        if user["phone_number"] == context.user_data["phone_number"]:
            if user["password"] == password:
                await update.message.reply_text("Вы успешно залогинились!",reply_markup=markup)
                context.user_data["is_logged"] = True
                correct_password = True
                return 
    if correct_password == False:
        await update.message.reply_text("Неверный пароль. Введите заново")
        context.user_data["login_password"] = True 
        return



    
            



    
    # with open("./objects.json",'w', encoding='utf8') as file:
    #     json.dump(objects, file, ensure_ascii=False, indent=2)
    # kb = [
    #   [InlineKeyboardButton("Главное меню", callback_data="main_menu")]]
    # markup = InlineKeyboardMarkup(kb)
    # await update.message.reply_text("Успешно записана хронология и сделан псих анализ", reply_markup=markup)
    

async def perepiska(update:Update, context:ContextTypes.DEFAULT_TYPE):

    new_object = {
    "phone_number": context.user_data.get("phone_number"),
    "name": context.user_data["name"],
    "history": []
}

    # 1. Загрузим существующий список
    with open("history.json", "r", encoding="utf8") as f:
        history = json.load(f)
    
    

    # 2. Проверяем, есть ли уже такой объект
    exists = any(
        item.get("phone_number") == new_object["phone_number"]
        and item.get("name") == new_object["name"]
        for item in history
    )

    # 3. Если нет — добавляем и сохраняем
    if not exists:
        history.append(new_object)
        with open("history.json", "w", encoding="utf8") as f:
            json.dump(history, f, ensure_ascii=False, indent=4)
    
    for hist in history:
        if hist["phone_number"] == context.user_data.get("phone_number") and hist["name"] == context.user_data["name"]:
            needed_history = hist["history"]


    
    name = context.user_data["name"]
    bio = context.user_data["bio"]
    purpose = context.user_data["purpose"]
    chronology = context.user_data["chronology"]
    psycho = context.user_data["psycho"]
    contextt = f"Имя человека, с которым общается наш герой:{name}\n\nИнформация об этом человеке:{bio},\n\n цель общения:{purpose}\n\n,Вот вся хронология событий от нашего героя:{chronology}\n\n, вот психологический портрет человека который взаимодействует с нашим героем:{psycho},\n"
    prompt = f"Вот что пишет главный герой тебе, обращаясь за помощью:\n{update.message.text}\nОЧЕНЬ ВАЖНО - ответь ему напрямую как будто бы говоришь с ним, чтобы он думал, что он настоящий, реальный"
    result = mainbot._call(contextt, prompt, needed_history)
    new = [
        {"role": "user",      "content": prompt},
        {"role": "assistant", "content": result}
    ]
    with open("history.json",'r', encoding='utf8') as file:
        hist = json.load(file)
    for obj in hist:
        if obj["phone_number"] == context.user_data.get("phone_number") and obj["name"] == context.user_data["name"]:
            obj["history"].extend(new)
            break
    with open("history.json",'w', encoding='utf8') as file:
        json.dump(hist,file, ensure_ascii=False, indent=4)
    await send_long_message(update.message, result)




async def message_router(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("perepiska",False) == True:

        await perepiska(update, context)
    elif context.user_data.get("registering_number", False) == True:
        context.user_data["registering_number"] = False
        await handle_number(update, context)
    elif context.user_data.get("registering_password", False) == True:
        context.user_data["registering_password"] = False
        await handle_password(update, context)
    elif context.user_data.get('waiting_for_date', False):
        context.user_data['waiting_for_date'] = False
        await handle_date(update,context)
    elif context.user_data.get("waiting_for_context", False):
        context.user_data["waiting_for_context"] = False 
        await handle_context(update, context)
    elif context.user_data.get("waiting_for_full_context", False):
        context.user_data["waiting_for_full_context"] = False 
        await handle_full_context(update, context)
    elif context.user_data.get("login_phone_number", False) == True:
        context.user_data["login_phone_number"] = False
        await handle_login_phone_number(update, context)
    elif context.user_data.get("login_password", False) == True:
        context.user_data["login_password"] = False 
        await handle_login_password(update, context)
    elif context.user_data.get("waiting_for_chronology_date", False) == True:
        
        if is_valid_date(update.message.text) == True:
            context.user_data["chronology_date"] = update.message.text 
            context.user_data["waiting_for_chronology"] = True
            context.user_data["waiting_for_chronology_date"] = False
            await update.message.reply_text("Теперь напишите то что случилось в этот день, либо если это переписка, то скиньте скрины(НО ТОЛЬКО ОДИН  СКРИНШОТ). Если скриншотов много, можете по одному их добавлять, на одну и ту же дату")
        else:
            await update.message.reply_text("Неверный формат!Напишите заново")
        # await add_hronology(update,context)
    elif context.user_data.get("waiting_for_chronology") == True:
        context.user_data["waiting_for_chronology"] = False
        date = context.user_data["chronology_date"]
        chronology = update.message.text 
        block = {
            "date":date, 
            "description":chronology
        }
        # block = f"{date}\n:{chronology}."
        with open("./objects.json","r", encoding='utf8') as file:
            objects = json.load(file)

        name = context.user_data["name_for_change_chronology"]
        for obj in objects:
            if obj["phone_number"] == context.user_data.get("phone_number") \
            and obj["name"] == context.user_data["name_for_change_chronology"]:
                lst = obj.setdefault("chronology", [])

                break
        
        d_new = datetime.strptime(date,"%d/%m/%Y") 
        inserted = False
        for i, e in enumerate(lst):
            if datetime.strptime(e["date"],"%d/%m/%Y") == d_new:
                e["description"] += "\n" + chronology
                inserted = True
                break


            elif datetime.strptime(e["date"],"%d/%m/%Y") > d_new:
                lst.insert(i, block)
                inserted = True
                break
           
        if not inserted:

            lst.append(block)




        with open("./objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        kb = [
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{phone_number}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{phone_number}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{phone_number}_{name}")],
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        text = json.dumps(lst, ensure_ascii=False)
        print(f"ТО ЧТО ПОПАДАЕТ В ХРОНИКА:{text}")
        result = chronology_analyzer._call(text)
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                obj["new_chronology"] = result 
            
                break 
        with open("objects.json",'w',encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        await update.message.reply_text("Успешно записана хронология. Жеалете продолжить добавлять новые детали или сделать псих анализ на основе хронологии?", reply_markup=markup)
        
        


        

        


    elif context.user_data.get("waiting_for_bio", False) == True:
        context.user_data["waiting_for_bio"] = False
        name = context.user_data["name_for_change_chronology"]
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == context.user_data.get("phone_number"):
                obj["bio"] = update.message.text 
                
                break 
        
        with open("objects.json",'w', encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        kb = [
            
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        await update.message.reply_text("Новая инфа записана", reply_markup=markup)







    elif context.user_data.get("waiting_for_creating_object_name", False) == True:
        context.user_data["new_object_name"] = update.message.text
        with open("./objects.json", "r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == context.user_data["new_object_name"] and obj["phone_number"] == context.user_data["phone_number"]:
                await update.message.reply_text("У вас уже есть обьект с таким именем!")
                return
        # context.user_data["new_object_name"] = update.message.text   
        context.user_data["waiting_for_creating_object_name"] = False
        context.user_data["waiting_for_creating_object_purpose"] = True
        await update.message.reply_text("Напишите цель общения")
                
    elif context.user_data.get("waiting_for_creating_object_purpose") == True:
        context.user_data["waiting_for_creating_object_purpose"] = False 
        context.user_data["new_object_purpose"] = update.message.text
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        with open("./objects.json","r",encoding='utf8') as file:
            objects = json.load(file)
        
        woman = {"phone_number":context.user_data.get("phone_number"), "name":context.user_data["new_object_name"], "purpose":context.user_data["new_object_purpose"]}
        objects.append(woman)
        with open("./objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)



        await update.message.reply_text("Обьект успешно создан!",reply_markup=markup)
        


async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("is_logged"):
        await update.message.reply_text("⚠️ Сначала войдите командой /login")
        return
    clear_user_flags(context)
    context.user_data["perepiska"] = False
    # user_id = update.effective_user.id

    # Собираем кнопки из objects.json
    kb = []
    with open("./objects.json", "r", encoding="utf8") as file:
        objects = json.load(file)

    for obj in objects:
        if obj["phone_number"] == context.user_data.get("phone_number"):
            # Берём первый предложение психологического портрета
            psycho_raw = obj.get("psycho", "")
            psycho = psycho_raw.split(".")[0] or "Нет информации"
            label = (
                f"Имя: {obj['name']}\n "
                f"Цель общения: {obj['purpose']}\n "
                f"Типаж: {psycho}\n"
            )
            cb_data = f"object_{context.user_data.get("phone_number")}_{obj['name']}"
            kb.append([InlineKeyboardButton(label, callback_data=cb_data)])

    # Кнопка добавления нового объекта
    kb.append([
        InlineKeyboardButton("Добавить новый объект", callback_data="add_new_object")
    ])

    markup = InlineKeyboardMarkup(kb)

    # Отправляем главное меню как ответ на команду /menu
    await update.message.reply_text(
        "👥 Главное меню — выберите объект или добавьте новый:",
        reply_markup=markup
    )


async def main_menu(update:Update, context:ContextTypes.DEFAULT_TYPE):
    
    phone_number = context.user_data.get("phone_number")
    kb = []
    with open("./objects.json",'r', encoding='utf8') as file:
        objects = json.load(file)
    for object in objects:
        if object["phone_number"] == phone_number:
            psycho_raw = object.get("psycho", "")
            psycho = psycho_raw.split(".")[0]
            if not psycho:
                psycho = "Нет информации"
            kb.append([InlineKeyboardButton(f"Имя:{object["name"]}\n Цель общения:{object["purpose"]}\n Типаж:{psycho}", callback_data=f"object_{phone_number}_{object["name"]}")])
    kb.append([InlineKeyboardButton("Добавить новый обьект",callback_data="add_new_object")])
    kb.append([InlineKeyboardButton("Инструкция", callback_data="instruction")])
    markup = InlineKeyboardMarkup(kb)
    await update.callback_query.message.edit_text("👥 Главное меню — выберите объект или добавьте новый:",reply_markup=markup)
    
              
    

  

async def show_object_profile(update:Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    
    data = query.data
    name = data.split("_")[-1]
    # user_id = data.split("_")[-2]
    phone_number = context.user_data.get("phone_number")
    kb = [
        [InlineKeyboardButton("Начать чат",callback_data=f"start_chat_{phone_number}_{name}")],
        [InlineKeyboardButton("Добавить информацию обьекте",callback_data=f"start_info_{phone_number}_{name}")],
        [InlineKeyboardButton("Посмотреть псих анализ обьекта", callback_data=f"psycho_analysis_see_{phone_number}_{name}")],
        [InlineKeyboardButton("Посмотреть ключевые точки общения", callback_data=f"lenta_{phone_number}_{name}")],
        [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
    ]
    markup = InlineKeyboardMarkup(kb)
    await query.message.edit_text("Выберите действие:",reply_markup=markup)

async def start(update:Update, context:ContextTypes.DEFAULT_TYPE):
    clear_user_flags(context)
    # await update.message.reply_text(f"Ваши флаги до:{context.user_data.get("is_logged")}, {context.user_data.get("phone_number")}")
    context.user_data.pop("is_logged", None)
    context.user_data.pop("phone_number", None)
    # await update.message.reply_text(f"Ваши флаги после:{context.user_data.get("is_logged")}, {context.user_data.get("phone_number")}")
    context.user_data["registering_number"] = True
    await update.message.reply_text("Напишите свой номер телефона")

async def login(update:Update, context:ContextTypes.DEFAULT_TYPE):
    clear_user_flags(context)
    context.user_data["login_phone_number"] = True
    await update.message.reply_text("Введите номер телефона")


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_for_chronology"):
        # Отключаем флаг ожидания только после завершения обработки
        date = context.user_data["chronology_date"]
        
        # Для хранения URL всех фотографий из сообщения
        urls = []
        
        # Обрабатываем ВСЕ фотографии в сообщении
        best_quality = update.message.photo[-1]
            
            # Получаем файл и его URL
        tg_file = await context.bot.get_file(best_quality.file_id)
        urls.append(tg_file.file_path)
        
        # Отправляем пользователю все URL
        await update.message.reply_text("Сохраненные фотографии:")
        for url in urls:
            await update.message.reply_text(url)
        
        # Выключаем режим ожидания
        context.user_data["waiting_for_chronology"] = False
        name = context.user_data["name_for_change_chronology"]
        chronology = photo_analyzer._call(name, urls)
        block = {
            "date":date, 
            "description":chronology
        }
        # block = f"{date}\n:{chronology}."
        with open("./objects.json","r", encoding='utf8') as file:
            objects = json.load(file)

        name = context.user_data["name_for_change_chronology"]
        for obj in objects:
            if obj["phone_number"] == context.user_data.get("phone_number") \
            and obj["name"] == context.user_data["name_for_change_chronology"]:
                lst = obj.setdefault("chronology", [])

                break
        
        d_new = datetime.strptime(date,"%d/%m/%Y") 
        inserted = False
        for i, e in enumerate(lst):
            if datetime.strptime(e["date"],"%d/%m/%Y") == d_new:
                e["description"] += "\n" + chronology
                inserted = True
                break


            elif datetime.strptime(e["date"],"%d/%m/%Y") > d_new:
                lst.insert(i, block)
                inserted = True
                break
           
        if not inserted:

            lst.append(block)




        with open("./objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        

        kb = [
            
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{context.user_data.get("phone_number")}_{name}")],
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)


        text = json.dumps(lst, ensure_ascii=False)
        print(f"ТО ЧТО ПОПАДАЕТ В ХРОНИКА:{text}")
        result = chronology_analyzer._call(text)
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)

        phone_number = context.user_data.get("phone_number")
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                obj["new_chronology"] = result 
            
                break 
        with open("objects.json",'w',encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)


        await update.message.reply_text("Успешно записана хронология. Жеалете продолжить добавлять новые детали или сделать псих анализ на основе хронологии?", reply_markup=markup)
        
   

MAX_LEN = 4000

async def send_long_message(message, text):
    for i in range(0, len(text), MAX_LEN):
        # передаём любые доп. параметры (например reply_markup) только в последнем куске
        chunk = text[i : i + MAX_LEN]
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        if i + MAX_LEN >= len(text):
            await message.reply_text(chunk, reply_markup=markup)
        else:
            await message.reply_text(chunk)
        # if i == 0 and i + MAX_LEN >= len(text):
        #     await message.reply_text(chunk, reply_markup=markup)
        # elif i == 0:
        #     await message.reply_text(chunk)
        # elif i + MAX_LEN >= len(text):
        #     await message.reply_text(chunk, reply_markup = markup)
        # else:
        #     await message.reply_text(chunk)

async def callback_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    if data == "main_menu":
        await main_menu(update,context)
    if data.startswith("object_"):
        await show_object_profile(update, context)
    

    if data.startswith("change_bio_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id
        phone_number = context.user_data.get("phone_number")

        context.user_data["waiting_for_bio"] = True 
        with open("objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                bio = obj.get("bio")
            
        await query.message.edit_text(f"Нынешняя информация о человеке:{bio}\nНапишите новую информацию о данном человеке")



    if data == "instruction":
        kb = [[InlineKeyboardButton("Главное меню", callback_data="main_menu")]]
        markup = InlineKeyboardMarkup(kb)
        await query.edit_message_text("""Как работает система:

Для начала выберите один из объектов, затем воспользуйтесь опцией «Добавить информацию» и нажмите «Добавить хронологию общения». После завершения вы также можете указать дополнительную информацию об объекте — кто он/она, биографические данные и т.д.

Чтобы сформировать психологический портрет объекта, необходимо вручную нажать кнопку «Начать психоанализ».
⚠️ Важно: если хронология общения или информация об объекте окажется недостаточной, анализ выполнен не будет.

Обратите внимание: начать взаимодействие с ботом можно только после добавления хотя бы части хронологии общения — без этого анализ невозможен.""", reply_markup=markup)


    if data.startswith("start_info_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        context.user_data["name_for_change_chronology"] = name 
        kb = [
            [InlineKeyboardButton("Добавить хронологию общения", callback_data=f"add_chronology_{phone_number}_{name}")],
            [InlineKeyboardButton("Начать псих-анализ", callback_data=f"start_psycho_analysis_{phone_number}_{name}")],
            [InlineKeyboardButton("Добавить информацию о самом обьекте", callback_data=f"change_bio_{phone_number}_{name}")],
            [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        await query.edit_message_text(
    text="Выберите, что вы хотите сделать",
    reply_markup=markup
)


    if data.startswith("lenta_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
            
        ]
        markup = InlineKeyboardMarkup(kb)
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                lenta = obj.get("new_chronology")
        if lenta:
            await send_long_message(query.message, lenta)
        else:
            await query.edit_message_text("Вы не добавили никакой хронологии общения с этой девушкой",reply_markup=markup)
    if data.startswith("add_chronology_"):
        name = data.split("_")[-1]
        # user_id = data.split("_")[-2]
        phone_number = context.user_data.get("phone_number")
        
        
        context.user_data["waiting_for_chronology_date"] = True
        await query.message.edit_text("Напишите дату, когда случилось то что вы хотите описать в формате день/месяц/год")
    
    
    if data.startswith("start_chat_"):
        name = data.split("_")[-1]
        
        with open("./objects.json",'r', encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == context.user_data.get("phone_number"):
                context.user_data["chronology"] = obj.get("chronology", [])
                context.user_data["psycho"] = obj.get("psycho")
                context.user_data["name"] = obj.get("name")
                context.user_data["purpose"] = obj.get("purpose")
                context.user_data["bio"] = obj.get("bio")
                break
        if not context.user_data.get("chronology") and not context.user_data.get("bio"):
            kb = [[InlineKeyboardButton("ГЛавное меню",callback_data="main_menu")]]
            markup = InlineKeyboardMarkup(kb)
            await query.message.edit_text("Напишите хоть какую то инфу об обьекте", reply_markup=markup)
            return
        context.user_data["perepiska"] = True
        await query.message.edit_text("Чат с ботом-романтиком активен!Начните писать")

    if data == "add_new_object":
        context.user_data["waiting_for_creating_object_name"] = True
        await query.message.edit_text("Напишите имя обьекта")


    if data.startswith("psycho_analysis_see_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id 
        phone_number = context.user_data.get("phone_number")
        psycho_portret = ""
        with open("./objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["phone_number"] == phone_number and obj["name"] == name:
                psycho_portret = obj.get("psycho", "Информация отсутствует, добавьте хоть какую-то информацию и хронологию общения")
        MAX_LEN = 4000
        

        await send_long_message(query.message, f"Вот психологический портрет {name}:\n\n{psycho_portret}")


    if data.startswith("start_psycho_analysis_"):
        name = data.split("_")[-1]
        # user_id = update.effective_user.id
        kb = [
            [InlineKeyboardButton("Главное меню",callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        phone_number = context.user_data.get("phone_number")
        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["name"] == name and obj["phone_number"] == phone_number:
                chronology = obj.get("chronology",[])
                bio = obj.get("bio", "")
                bio_length = len(bio.strip())
                chronology_length = sum(len(item.get("description", "")) for item in chronology)

                if not chronology and not bio:
                    await update.callback_query.message.edit_text("У вашего обьекта нет био и хронологии!", reply_markup=markup)
                    return
                

                elif bio_length < 100 and chronology_length < 400:
                    await update.callback_query.message.edit_text(f"Слишком мало информации для анализа, chronnology:{chronology_length}, bio:{bio_length}", reply_markup=markup)
                    return
                else:
                    await update.callback_query.message.edit_text(f"Начало анализа...")
                
                break

        text = "\n".join(f"{e['date']}: {e['description']}" for e in chronology)
        text += f"\n{bio}"
        result = psycho_analysis._call(text)

        with open("objects.json","r", encoding='utf8') as file:
            objects = json.load(file)
        for obj in objects:
            if obj["phone_number"] == phone_number and obj["name"] == name:
                
                obj["psycho"] = result

        with open("objects.json","w", encoding='utf8') as file:
            json.dump(objects, file, ensure_ascii=False, indent=2)
        kb = [
            [InlineKeyboardButton("Главное меню", callback_data="main_menu")]
        ]
        markup = InlineKeyboardMarkup(kb)
        await update.callback_query.message.reply_text("Псих анализ готов. Чтобы посмотреть зайдите в меню", reply_markup=markup)
       
        
async def logout(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("is_logged") == True:
        clear_user_flags(context)
        context.user_data.pop("is_logged", None)
        context.user_data.pop("phone_number", None)
        await update.message.reply_text(f"Вы вышли из аккаунта, {context.user_data.keys()}")
    else:
        await update.message.reply_text("Вы и так не залогинены")





if __name__ == "__main__":
    print("Бот запущен...")
    app = ApplicationBuilder().token(TELEGRAM_API).build()
    
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_router))
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("login",login))
    app.add_handler(CommandHandler("menu",menu_command))
    app.add_handler(CommandHandler("logout", logout))
    app.add_handler(CallbackQueryHandler(callback_handler ))
    
    app.add_handler(MessageHandler(filters.PHOTO , photo_handler))


    app.run_polling()