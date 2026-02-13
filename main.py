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
from core.scheduler import SearchScheduler
from telegram.formatter import PostFormatter
from core.image_editor import ImageEditor # <--- NOVO IMPORT

# Carrega as variáveis de ambiente (.env)
load_dotenv()

# --- INSTÂNCIAS GLOBAIS ---
db = DatabaseManager()
converter = LinkConverter()
ali_scraper = AliExpressScraper()
ai_expert = AIExpert()
formatter = PostFormatter()
image_editor = ImageEditor() # <--- INICIALIZANDO O EDITOR

# Lista base de produtos (será mesclada com tendências pelo Scheduler)
PALAVRAS_CHAVE = [
    "cosrx snail mucin essence", "beauty of joseon relief sun", "anua 77 toner",
    "skin1004 centella ampoule", "laneige lip mask", "tirtir red cushion",
    "the ordinary niacinamide", "cerave moisturizing cream", "la roche posay cicaplast",
    "rare beauty blush", "sol de janeiro 62", "olaplex 3", "color wow dream coat",
    "mielle rosemary oil", "fenty beauty gloss", "glow recipe watermelon",
    "panoxyl wash", "mixsoon bean essence", "round lab sunscreen"
]

# Inicializa o agendador
scheduler = SearchScheduler(PALAVRAS_CHAVE)

def processar_oferta(url_produto):
    """
    Processa uma URL e retorna True se a postagem for bem-sucedida.
    Agora inclui a aplicação do SELO na imagem.
    """
    if db.produto_ja_existe(url_produto):
        return False

    dados = ali_scraper.capturar_dados(url_produto)
    if not dados:
        return False

    print(f"💰 Produto Válido Encontrado: {dados['nome'][:40]}...")
    
    link_final = converter.identificar_e_converter(dados['url_original'])
    dados['url_afiliado'] = link_final

    legenda_crua = ai_expert.gerar_legenda_persuasiva(dados)
    legenda_final = formatter.preparar_legenda(legenda_crua, dados['nota'])

    # --- NOVO: APLICAÇÃO DE SELO NA IMAGEM ---
    print("🎨 A aplicar selo personalizado na imagem...")
    midia_para_postar = image_editor.aplicar_selo(dados['imagem_url'])

    db.salvar_produto(dados)

    # Enviamos a midia_para_postar (que é o arquivo com selo) em vez do link direto
    sucesso = postar_no_canal(legenda_final, midia_para_postar, link_botao=link_final)
    
    if sucesso:
        print(f"✅ Postagem realizada com sucesso!")
        return True
    
    return False

def executar_ronda():
    """
    Tenta encontrar e postar pelo menos UM produto.
    Se falhar, tenta novos termos até obter sucesso ou atingir o limite de tentativas.
    """
    postou_algo = False
    tentativas = 0
    max_tentativas = 5 # Limite de segurança

    while not postou_algo and tentativas < max_tentativas:
        tentativas += 1
        termo, tipo_busca = scheduler.definir_proximo_termo()
        agora = datetime.now().strftime("%H:%M:%S")
        
        print(f"\n[{agora}] 🕵️‍♂️ TENTATIVA {tentativas}/{max_tentativas} | MODO: {tipo_busca} | TERMO: '{termo.upper()}'")
        
        urls = ali_scraper.pesquisar_produtos(termo, limite=3)
        
        if not urls:
            print(f"❌ Nenhum link encontrado para '{termo}'. Tentando outro termo em 10s...")
            time.sleep(10)
            continue

        print(f"📦 Analisando {len(urls)} links potenciais...")
        for url in urls:
            if processar_oferta(url):
                postou_algo = True
                break # Para o loop de URLs pois já postou um
            
            # Pequeno delay entre análises de links do mesmo termo
            time.sleep(random.uniform(2, 5))
        
        if not postou_algo:
            print(f"⚠️ Termo '{termo}' não rendeu posts válidos (nicho/nota/repetido). Próximo termo...")
            time.sleep(15)

    return postou_algo

if __name__ == "__main__":
    print("🚀 BOT K-BEAUTY & GLOBAL: MODO PERSISTENTE + VISUAL ATIVADO")
    
    try:
        while True:
            # Só sai da função executar_ronda() quando postar algo ou falhar 5 vezes
            sucesso_ronda = executar_ronda()
            
            # Pausa longa apenas se tiver postado algo
            minutos_espera = scheduler.calcular_proxima_pausa()
            
            # Se a ronda falhou totalmente (ex: API offline), reduzimos a pausa para 5 min para re-tentar logo
            if not sucesso_ronda:
                print("\n🚨 Nenhuma oferta postada após várias tentativas. Re-tentando em 5 minutos...")
                minutos_espera = 5
            
            proxima_varredura = datetime.fromtimestamp(time.time() + (minutos_espera * 60)).strftime("%H:%M")
            print(f"\n💤 Próxima varredura às {proxima_varredura} ({minutos_espera} min)...")
            time.sleep(60 * minutos_espera)
            
    except KeyboardInterrupt:
        print("\n🛑 Bot encerrado manualmente.")