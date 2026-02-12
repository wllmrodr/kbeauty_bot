import os
import telebot
from telebot import types
from dotenv import load_dotenv

# Carrega as variáveis de ambiente (Token e ID do Canal)
load_dotenv()

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHANNEL_ID = os.getenv('TELEGRAM_CHANNEL_ID')

# Inicializa a instância do bot
bot = telebot.TeleBot(TOKEN)

def postar_no_canal(texto_html, imagem_url=None, link_botao=None):
    """
    Envia ofertas para o canal utilizando o modo HTML.
    O HTML é mais robusto que o Markdown e aceita caracteres especiais sem quebrar.
    Inclui trava de segurança para limite de caracteres em legendas de fotos.
    """
    markup = None
    if link_botao:
        # Cria o botão de compra estilizado
        markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton("🛒 COMPRAR AGORA", url=link_botao)
        markup.add(btn)

    try:
        if imagem_url:
            # Trava de segurança: Legendas de fotos no Telegram têm limite de 1024 caracteres.
            # Cortamos o texto se necessário para garantir que o post não falhe.
            legenda_segura = texto_html[:1020] + "..." if len(texto_html) > 1024 else texto_html
            
            # Envia foto com legenda em HTML
            bot.send_photo(
                chat_id=CHANNEL_ID, 
                photo=imagem_url, 
                caption=legenda_segura, 
                parse_mode='HTML', 
                reply_markup=markup
            )
        else:
            # Mensagens de texto puras têm limite de 4096 caracteres.
            bot.send_message(
                chat_id=CHANNEL_ID, 
                text=texto_html, 
                parse_mode='HTML', 
                reply_markup=markup
            )
        
        print("✅ Telegram: Postagem publicada com sucesso em modo HTML.")
        return True

    except Exception as e:
        print(f"⚠️ Erro ao postar em HTML: {e}")
        
        # Fallback de Segurança: Se o HTML falhar, tenta enviar como texto puro
        try:
            print("🔄 Tentando envio em modo texto simples (Fallback)...")
            texto_puro = texto_html.replace('<b>', '').replace('</b>', '').replace('<i>', '').replace('</i>', '')
            if imagem_url:
                bot.send_photo(chat_id=CHANNEL_ID, photo=imagem_url, caption=texto_puro[:1024], parse_mode=None, reply_markup=markup)
            else:
                bot.send_message(chat_id=CHANNEL_ID, text=texto_puro[:4000], parse_mode=None, reply_markup=markup)
            return True
        except Exception as e_final:
            print(f"❌ Falha crítica no Telegram: {e_final}")
            return False

if __name__ == "__main__":
    # Teste rápido de conexão
    print("🚀 Testando motor do Telegram...")
    teste = postar_no_canal("<b>Teste de Conexão</b>\nO bot está online e pronto!")
    if teste:
        print("✅ Motor do Telegram operacional.")
    else:
        print("❌ Verifique o TOKEN e o CHANNEL_ID no seu .env")