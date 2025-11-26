import json
from telegram import *
from telegram.ext import *

# ==== Stockage simple dans un fichier ====
PRODUCTS_FILE = "products.json"

def load_products():
    try:
        with open(PRODUCTS_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_products(products):
    with open(PRODUCTS_FILE, "w") as f:
        json.dump(products, f, indent=4)

# ==== COMMANDES PRINCIPALES ====
async def start(update: Update, context: CallbackContext):
    keyboard = [
        ["🏪 Boutique", "ℹ️ Description"]
    ]
    await update.message.reply_text(
        "Bienvenue dans votre mini boutique Telegram !",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

# ==== MENU BOUTIQUE ====
async def shop_menu(update: Update, context: CallbackContext):
    keyboard = [
        ["➕ Ajouter un produit", "📦 Voir les produits"],
        ["⬅️ Retour"]
    ]
    await update.message.reply_text("Menu Boutique :", 
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))

# ==== AJOUT PRODUIT (dialogue) ====

async def add_product(update: Update, context: CallbackContext):
    await update.message.reply_text("Nom du produit ?")
    return 1

async def ask_price(update: Update, context: CallbackContext):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("Prix du produit ?")
    return 2

async def ask_video(update: Update, context: CallbackContext):
    context.user_data["price"] = update.message.text
    await update.message.reply_text("Envoie la vidéo du produit 🎥")
    return 3

async def save_product(update: Update, context: CallbackContext):
    video = update.message.video.file_id
    products = load_products()
    products.append({
        "name": context.user_data["name"],
        "price": context.user_data["price"],
        "video": video
    })
    save_products(products)
    await update.message.reply_text("Produit enregistré ✔️")
    return ConversationHandler.END

# ==== VOIR PRODUITS ====
async def view_products(update: Update, context: CallbackContext):
    products = load_products()
    if not products:
        await update.message.reply_text("Aucun produit disponible.")
        return
    for p in products:
        await update.message.reply_video(
            video=p["video"],
            caption=f"🛒 {p['name']}\n💶 Prix : {p['price']} €"
        )

# ==== DESCRIPTION ====
async def description(update: Update, context: CallbackContext):
    text = (
        "ℹ️ **Description de notre entreprise**\n"
        "Nous sommes spécialisés dans la vente de produits de qualité.\n"
        "Merci de votre visite !"
    )
    await update.message.reply_markdown(text)

# ==== ROUTAGE ====

async def handle_buttons(update: Update, context: CallbackContext):
    msg = update.message.text

    if msg == "🏪 Boutique":
        return await shop_menu(update, context)

    if msg == "➕ Ajouter un produit":
        return await add_product(update, context)

    if msg == "📦 Voir les produits":
        return await view_products(update, context)

    if msg == "ℹ️ Description":
        return await description(update, context)

    if msg == "⬅️ Retour":
        return await start(update, context)

async def cancel(update: Update, context: CallbackContext):
    await update.message.reply_text("Opération annulée.")
    return ConversationHandler.END

# ==== MAIN =====

def main():
    app = Application.builder().token("YOUR_BOT_TOKEN").build()

    conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^(➕ Ajouter un produit)$"), add_product)],
        states={
            1: [MessageHandler(filters.TEXT, ask_price)],
            2: [MessageHandler(filters.TEXT, ask_video)],
            3: [MessageHandler(filters.VIDEO, save_product)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.TEXT, handle_buttons))

    print("Bot lancé…")
    app.run_polling()

if __name__ == "__main__":
    main()
