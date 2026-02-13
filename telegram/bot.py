import os
import telebot
from telebot import types
from dotenv import load_dotenv

# Carrega as variáveis de ambiente
load_dotenv()

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHANNEL_ID = os.getenv('TELEGRAM_CHANNEL_ID')

bot = telebot.TeleBot(TOKEN)

def postar_no_canal(texto_html, imagem_url=None, link_botao=None):
    """
    Envia ofertas para o canal utilizando o modo HTML.
    Removido o sufixo '...' automático para evitar o visual de recorte feio.
    """
    markup = None
    if link_botao:
        markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton("🛒 COMPRAR AGORA", url=link_botao)
        markup.add(btn)

    try:
        if imagem_url:
            # O limite do Telegram para legendas de fotos é 1024 caracteres.
            # Apenas cortamos o excesso se ultrapassar, sem adicionar o "..." inestético.
            legenda_segura = texto_html[:1024] if len(texto_html) > 1024 else texto_html
            
            bot.send_photo(
                chat_id=CHANNEL_ID, 
                photo=imagem_url, 
                caption=legenda_segura, 
                parse_mode='HTML', 
                reply_markup=markup
            )
        else:
            bot.send_message(
                chat_id=CHANNEL_ID, 
                text=texto_html, 
                parse_mode='HTML', 
                reply_markup=markup
            )
        
        print("✅ Telegram: Postagem publicada com sucesso.")
        return True

    except Exception as e:
        print(f"⚠️ Erro ao postar: {e}")
        return False