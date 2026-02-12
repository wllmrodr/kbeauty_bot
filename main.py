import time
import os
import random
from datetime import datetime
from dotenv import load_dotenv

# Importação dos módulos do projeto
from scrapers.ali_motor import AliExpressScraper
from core.converter import LinkConverter
from database.manager import DatabaseManager
from telegram.bot import postar_no_canal
from core.ai_expert import AIExpert

# Carrega as variáveis de ambiente (.env)
load_dotenv()

# --- INSTÂNCIAS GLOBAIS ---
db = DatabaseManager()
converter = LinkConverter()
ali_scraper = AliExpressScraper()
ai_expert = AIExpert()

# --- CONFIGURAÇÃO DE BUSCA ESTRATÉGICA ---
PALAVRAS_CHAVE = [
    # K-Beauty
    "cosrx snail mucin essence", "beauty of joseon relief sun", "anua 77 toner",
    "skin1004 centella ampoule", "laneige lip mask", "tirtir red cushion",
    # Marcas Globais Tendência
    "the ordinary niacinamide", "cerave moisturizing cream", "la roche posay cicaplast",
    "rare beauty blush", "sol de janeiro 62", "olaplex 3", "color wow dream coat",
    "mielle rosemary oil", "fenty beauty gloss", "glow recipe watermelon"
]

def processar_oferta(url_produto):
    """Ciclo completo de processamento de uma URL específica."""
    print(f"🧐 Analisando detalhadamente: {url_produto[:50]}...")

    if db.produto_ja_existe(url_produto):
        print("⏭️  Link já existe no banco de dados. Pulando.")
        return

    dados = ali_scraper.capturar_dados(url_produto)
    if not dados:
        # O motor já imprime o motivo (nicho ou nota baixa)
        return

    print(f"💰 Produto válido: {dados['nome'][:40]}... | Nota: {dados['nota']}")
    
    link_final = converter.identificar_e_converter(dados['url_original'])
    dados['url_afiliado'] = link_final

    print("🤖 IA Expert redigindo a legenda...")
    legenda_ai = ai_expert.gerar_legenda_persuasiva(dados)

    db.salvar_produto(dados)

    sucesso = postar_no_canal(legenda_ai, dados['imagem_url'], link_botao=link_final)
    
    if sucesso:
        print(f"✅ Publicado com sucesso!")
    else:
        print("❌ Erro ao enviar para o Telegram.")

def ciclo_de_descoberta():
    """Escolhe um termo e processa os achados."""
    termo = random.choice(PALAVRAS_CHAVE)
    agora = datetime.now().strftime("%H:%M:%S")
    print(f"\n[{agora}] 🕵️‍♂️ BUSCANDO POR: '{termo.upper()}'")
    
    urls = ali_scraper.pesquisar_produtos(termo, limite=3)
    
    if not urls:
        print(f"❓ Nenhum link novo ou válido encontrado para '{termo}'.")
        return

    print(f"📦 Encontrados {len(urls)} links potenciais. Processando...")
    for url in urls:
        processar_oferta(url)
        # Delay entre posts para evitar detecção
        time.sleep(random.uniform(5, 10))

if __name__ == "__main__":
    print("🚀 K-Beauty & Global Beauty Bot Iniciado!")
    
    try:
        while True:
            ciclo_de_descoberta()
            
            espera = random.randint(15, 25)
            print(f"\n💤 Ciclo concluído. Próxima varredura em {espera} minutos...")
            time.sleep(60 * espera)
            
    except KeyboardInterrupt:
        print("\n🛑 Bot interrompido pelo utilizador.")