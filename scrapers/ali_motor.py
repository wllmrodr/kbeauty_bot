import requests
import os
import time
import hashlib
import re
import json
from dotenv import load_dotenv

# Carrega as variáveis de ambiente (.env)
load_dotenv()

class AliExpressScraper:
    def __init__(self):
        """
        Motor do AliExpress otimizado para Beleza Global e K-Beauty.
        Inclui filtros de nicho e verificações de integridade de dados.
        """
        def clean(val): return str(val).strip().replace("'", "").replace('"', "") if val else ''
        
        self.app_key = clean(os.getenv('ALI_APP_KEY'))
        self.app_secret = clean(os.getenv('ALI_APP_SECRET'))
        self.tracking_id = clean(os.getenv('ALI_TRACKING_ID'))
        self.api_url = "https://api-sg.aliexpress.com/sync"

        # Blacklist para evitar categorias indesejadas (ex: Automotivo)
        self.forbidden_keywords = [
            'carro', 'veículo', 'peça', 'pneu', 'motor', 'volante', 
            'clio', 'ferramenta', 'tapete', 'mecanismo'
        ]

        # Lista expandida de Keywords e Marcas de Tendência
        self.keywords_nicho = [
            'k-beauty', 'kbeauty', 'skincare', 'pele', 'sérum', 'serum', 'creme', 'toner',
            'maquiagem', 'makeup', 'hair', 'cabelo', 'shampoo', 'óleo', 'oil',
            'cosrx', 'anua', 'joseon', 'laneige', 'skin1004', 'tirtir', 'rom&nd',
            'ordinary', 'cerave', 'la roche', 'posay', 'rare beauty', 'sol de janeiro',
            'olaplex', 'color wow', 'mielle', 'fenty', 'glow recipe', 'vichy', 'bioderma'
        ]

    def _safe_float(self, valor):
        """
        Limpa strings sujas (com %, R$, etc) e converte para float com segurança.
        """
        if not valor:
            return 0.0
        try:
            # Remove tudo o que não for número ou ponto/vírgula
            valor_limpo = re.sub(r'[^\d.,]', '', str(valor))
            # Garante o formato decimal com ponto
            valor_limpo = valor_limpo.replace(',', '.')
            return float(valor_limpo)
        except:
            return 0.0

    def _gerar_assinatura(self, params):
        """Gera a assinatura MD5 necessária para autenticação na API do AliExpress."""
        keys = sorted(params.keys())
        query = self.app_secret
        for key in keys:
            query += f"{key}{params[key]}"
        query += self.app_secret
        return hashlib.md5(query.encode('utf-8')).hexdigest().upper()

    def _validar_nicho(self, titulo):
        """Verifica se o produto pertence ao universo de cosméticos/beleza."""
        titulo_lower = titulo.lower()
        if any(bad in titulo_lower for bad in self.forbidden_keywords):
            return False
        return any(kw in titulo_lower for kw in self.keywords_nicho)

    def extrair_id(self, url):
        """Extrai o ID numérico do produto a partir da URL."""
        match = re.search(r"item/(\d+)\.html", url)
        return match.group(1) if match else None

    def capturar_dados(self, url):
        """
        Obtém os detalhes técnicos do produto e valida a qualidade (Nota e Nicho).
        """
        product_id = self.extrair_id(url)
        if not product_id:
            return None

        params = {
            'app_key': self.app_key,
            'method': 'aliexpress.affiliate.productdetail.get',
            'timestamp': str(int(time.time() * 1000)),
            'format': 'json',
            'v': '2.0',
            'sign_method': 'md5',
            'product_ids': product_id,
            'target_currency': 'BRL',
            'target_language': 'PT',
            'tracking_id': self.tracking_id,
            'fields': 'product_title,product_main_image_url,target_sale_price,evaluate_rate,discount'
        }
        params['sign'] = self._gerar_assinatura(params)

        try:
            response = requests.get(self.api_url, params=params, timeout=15)
            res_json = response.json()
            
            result = res_json.get('aliexpress_affiliate_productdetail_get_response', {}).get('resp_result', {}).get('result', {})
            products = result.get('products', {}).get('product', [])
            
            if not products:
                return None
            
            item = products[0]
            nome = item.get('product_title')
            
            # Validação de Nicho
            if not self._validar_nicho(nome):
                print(f"🚫 Filtro: Produto fora do nicho de beleza ({nome[:30]}...)")
                return None

            # --- LÓGICA DE PRECISÃO NA AVALIAÇÃO ---
            nota_raw = self._safe_float(item.get('evaluate_rate', 0))
            
            # Se a nota for maior que 5, a API mandou uma porcentagem (ex: 91.1)
            # Convertemos para a escala de 5 estrelas (91.1 / 20 = 4.55)
            if nota_raw > 5:
                nota = nota_raw / 20
            else:
                nota = nota_raw

            # Filtro de Qualidade Mínima (após normalização)
            if nota < 4.5:
                print(f"📉 Filtro: Nota baixa ({round(nota, 1)}) para {nome[:30]}...")
                return None

            # Extração de Preço
            p_atual = self._safe_float(item.get('target_sale_price', 0))
            desconto = item.get('discount', '0%')

            return {
                'nome': nome,
                'preco_atual': round(p_atual, 2),
                'nota': round(nota, 1),
                'desconto': desconto if '%' in desconto else f"{desconto}%",
                'imagem_url': item.get('product_main_image_url'),
                'url_original': url,
                'plataforma': 'aliexpress'
            }
        except Exception as e:
            print(f"❌ Erro ao capturar dados do AliExpress: {e}")
            return None

    def pesquisar_produtos(self, palavra_chave, limite=5):
        """
        Realiza a pesquisa de novos produtos baseada em palavras-chave.
        """
        params = {
            'app_key': self.app_key,
            'method': 'aliexpress.affiliate.product.query',
            'timestamp': str(int(time.time() * 1000)),
            'format': 'json',
            'v': '2.0',
            'sign_method': 'md5',
            'keywords': palavra_chave,
            'page_size': str(limite),
            'tracking_id': self.tracking_id,
            'target_currency': 'BRL'
        }
        params['sign'] = self._gerar_assinatura(params)

        try:
            response = requests.get(self.api_url, params=params, timeout=15)
            res_json = response.json()
            
            result = res_json.get('aliexpress_affiliate_product_query_response', {}).get('resp_result', {}).get('result', {})
            products = result.get('products', {}).get('product', [])
            
            # Retorna apenas links de produtos que passam no filtro inicial de nicho
            return [p.get('product_detail_url') for p in products if self._validar_nicho(p.get('product_title', ''))]
        except Exception as e:
            print(f"❌ Erro na pesquisa do AliExpress: {e}")
            return []

if __name__ == "__main__":
    # Teste rápido de motor
    scraper = AliExpressScraper()
    print("📡 Testando motor AliExpress...")
    resultado = scraper.pesquisar_produtos("cosrx snail mucin", limite=1)
    if resultado:
        print(f"✅ Motor operacional. Link encontrado: {resultado[0]}")
    else:
        print("⚠️ Motor ligado, mas nenhum produto novo encontrado para este termo.")