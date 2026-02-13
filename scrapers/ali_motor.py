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
        Motor do AliExpress otimizado para o mercado brasileiro.
        Agora inclui filtros geográficos para evitar itens indisponíveis no BR.
        """
        def clean(val): return str(val).strip().replace("'", "").replace('"', "") if val else ''
        
        self.app_key = clean(os.getenv('ALI_APP_KEY'))
        self.app_secret = clean(os.getenv('ALI_APP_SECRET'))
        self.tracking_id = clean(os.getenv('ALI_TRACKING_ID'))
        self.api_url = "https://api-sg.aliexpress.com/sync"

        # Blacklist para evitar categorias indesejadas
        self.forbidden_keywords = [
            'carro', 'veículo', 'peça', 'pneu', 'motor', 'volante', 
            'clio', 'ferramenta', 'tapete', 'mecanismo'
        ]

        # Nicho de Beleza e Marcas Virais
        self.keywords_nicho = [
            'k-beauty', 'kbeauty', 'skincare', 'pele', 'sérum', 'serum', 'creme', 'toner',
            'maquiagem', 'makeup', 'hair', 'cabelo', 'shampoo', 'óleo', 'oil',
            'cosrx', 'anua', 'joseon', 'laneige', 'skin1004', 'tirtir', 'rom&nd',
            'ordinary', 'cerave', 'la roche', 'posay', 'rare beauty', 'sol de janeiro',
            'olaplex', 'color wow', 'mielle', 'fenty', 'glow recipe', 'vichy', 'bioderma'
        ]

    def _safe_float(self, valor):
        if not valor: return 0.0
        try:
            limpo = re.sub(r'[^\d.,]', '', str(valor)).replace(',', '.')
            return float(limpo)
        except: return 0.0

    def _gerar_assinatura(self, params):
        keys = sorted(params.keys())
        query = self.app_secret
        for key in keys: query += f"{key}{params[key]}"
        query += self.app_secret
        return hashlib.md5(query.encode('utf-8')).hexdigest().upper()

    def _validar_nicho(self, titulo):
        titulo_lower = titulo.lower()
        if any(bad in titulo_lower for bad in self.forbidden_keywords): return False
        return any(kw in titulo_lower for kw in self.keywords_nicho)

    def extrair_id(self, url):
        match = re.search(r"item/(\d+)\.html", url)
        return match.group(1) if match else None

    def _limpar_url_padrao(self, url):
        id_produto = self.extrair_id(url)
        if id_produto:
            return f"https://www.aliexpress.com/item/{id_produto}.html"
        return url.split('?')[0]

    def capturar_dados(self, url):
        product_id = self.extrair_id(url)
        if not product_id: return None

        # ADICIONADO: ship_to_country=BR para garantir disponibilidade local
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
            'ship_to_country': 'BR', # 🇧🇷 Filtro Geográfico
            'tracking_id': self.tracking_id,
            'fields': 'product_title,product_main_image_url,target_sale_price,evaluate_rate,discount'
        }
        params['sign'] = self._gerar_assinatura(params)

        try:
            response = requests.get(self.api_url, params=params, timeout=15)
            res_json = response.json()
            items = res_json.get('aliexpress_affiliate_productdetail_get_response', {}).get('resp_result', {}).get('result', {}).get('products', {}).get('product', [])
            
            if not items: return None
            item = items[0]
            nome = item.get('product_title')
            
            # 1. Filtro de Nicho
            if not self._validar_nicho(nome):
                return None

            # 2. Filtro de Preço Válido (Se o preço vier zerado para o BR, o item está indisponível)
            preco_raw = self._safe_float(item.get('target_sale_price', 0))
            if preco_raw <= 0:
                print(f"🌍 Filtro Geográfico: Item indisponível para entrega no Brasil ({nome[:30]}...)")
                return None

            # 3. Normalização da Nota
            nota_raw = self._safe_float(item.get('evaluate_rate', 0))
            nota = nota_raw / 20 if nota_raw > 5 else nota_raw
            if nota < 4.5:
                return None

            return {
                'nome': nome,
                'preco_atual': round(preco_raw, 2),
                'nota': round(nota, 1),
                'desconto': str(item.get('discount', '0%')),
                'imagem_url': item.get('product_main_image_url'),
                'url_original': self._limpar_url_padrao(url),
                'plataforma': 'aliexpress'
            }
        except Exception as e:
            print(f"❌ Erro captura Ali: {e}")
            return None

    def pesquisar_produtos(self, palavra_chave, limite=5):
        # ADICIONADO: ship_to_country=BR na busca também
        params = {
            'app_key': self.app_key, 
            'method': 'aliexpress.affiliate.product.query',
            'timestamp': str(int(time.time() * 1000)), 
            'format': 'json', 
            'v': '2.0',
            'sign_method': 'md5', 
            'keywords': palavra_chave, 
            'page_size': str(limite),
            'ship_to_country': 'BR', # 🇧🇷 Busca apenas o que entrega aqui
            'tracking_id': self.tracking_id, 
            'target_currency': 'BRL'
        }
        params['sign'] = self._gerar_assinatura(params)
        try:
            res = requests.get(self.api_url, params=params, timeout=15).json()
            prods = res.get('aliexpress_affiliate_product_query_response', {}).get('resp_result', {}).get('result', {}).get('products', {}).get('product', [])
            
            return [self._limpar_url_padrao(p.get('product_detail_url')) 
                    for p in prods if self._validar_nicho(p.get('product_title', ''))]
        except: return []