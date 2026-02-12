import os
import telebot
from dotenv import load_dotenv

# 1. Carrega as variáveis (Certifique-se que o .env existe na raiz)
load_dotenv()

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHANNEL_ID = os.getenv('TELEGRAM_CHANNEL_ID')

# 2. Inicializa o Bot
bot = telebot.TeleBot(TOKEN)

# 3. Teste Pragmático: Enviar uma mensagem
try:
    print(f"Tentando falar com o canal {CHANNEL_ID}...")
    bot.send_message(CHANNEL_ID, "🚀 Teste de conexão: O motor está ligado!")
    print("✅ Sucesso! O bot postou no canal. As chaves estão OK.")
except Exception as e:
    print(f"❌ Falhou: {e}")
    print("\nDica do Sócio: Verifique se o Bot é ADMINISTRADOR do canal.")