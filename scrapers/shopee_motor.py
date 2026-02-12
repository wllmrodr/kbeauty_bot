import requests
import os
import re
import json
import time
import random
from dotenv import load_dotenv

# Carrega as variáveis de ambiente (.env)
load_dotenv()

class ShopeeScraper:
    def __init__(self):
        """
        Motor Shopee com mimetismo de sessão e filtros expandidos para Beleza Global.
        Mantém a persistência de cookies para evitar o erro 403 Forbidden.
        """
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            'X-Api-Source': 'pc',
            'X-Shopee-Language': 'pt',
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': 'https://shopee.com.br/',
            'Origin': 'https://shopee.com.br'
        }

        # --- BLACKLIST DE SEGURANÇA (ANTI-ERRO) ---
        self.forbidden_keywords = [
            'carro', 'veículo', 'automotivo', 'peça', 'pneu', 'motor', 
            'volante', 'clio 4', 'clio 3', 'clio 2', 'mecanismo', 
            'ferramenta', 'tapete', 'estofado', 'painel', 'porta-copos'
        ]

        # --- KEYWORDS EXPANDIDAS (BELEZA GLOBAL & K-BEAUTY) ---
        # Sincronizado com o motor do AliExpress para consistência
        self.keywords_nicho = [
            # Core: K-Beauty
            'k-beauty', 'kbeauty', 'coreano', 'coreana', 'cosrx', 'anua', 
            'beauty of joseon', 'laneige', 'innisfree', 'skin1004', 'centella',
            
            # Expansão: Skincare & Dermo
            'skincare', 'pele', 'rosto', 'sérum', 'serum', 'creme', 'tônico', 
            'toner', 'essência', 'essence', 'ampola', 'máscara', 'mask', 
            'hidratante', 'protetor solar', 'sunscreen', 'vitamina c', 
            'retinol', 'niacinamide', 'ácido', 'acid', 'limpeza', 'cleanser',
            
            # Marcas Globais
            'cerave', 'ordinary', 'laroche', 'vichy', 'eucerin', 'bioderma', 
            'inkey', 'caudalie', 'paula', 'drunk elephant',
            
            # Maquilhagem & Haircare
            'maquiagem', 'makeup', 'batom', 'rimel', 'mascara', 'base', 
            'corretivo', 'blush', 'gloss', 'cabelo', 'hair', 'shampoo', 
            'condicionador', 'óleo', 'perfume', 'fragrância'
        ]

    def _aquecer_sessao(self):
        """Visita a home para capturar cookies antes de chamar a API."""
        try:
            self.session.get("https://shopee.com.br/", headers=self.headers, timeout=10)
            time.sleep(random.uniform(1, 2))
        except:
            pass

    def _validar_nicho(self, titulo):
        """Valida se o produto pertence ao nicho de beleza global."""
        titulo_lower = titulo.lower()
        if any(bad in titulo_lower for bad in self.forbidden_keywords):
            return False
        return any(kw in titulo_lower for kw in self.keywords_nicho)

    def extrair_ids(self, url):
        """Extrai ShopID e ItemID de links Shopee."""
        if 'shope.ee' in url:
            try:
                res = self.session.get(url, headers=self.headers, allow_redirects=True, timeout=10)
                url = res.url
            except: pass

        match = re.search(r"i\.(\d+)\.(\d+)", url)
        if match: return match.group(1), match.group(2)
        
        match_alt = re.search(r"product/(\d+)/(\d+)", url)
        if match_alt: return match_alt.group(1), match_alt.group(2)
            
        return None, None

    def pesquisar_produtos(self, palavra_chave, limite=5):
        """Pesquisa produtos com mimetismo de sessão."""
        self._aquecer_sessao()
        search_url = "https://shopee.com.br/api/v4/search/search_items"
        params = {
            "by": "relevancy", "keyword": palavra_chave, "limit": limite,
            "newest": 0, "order": "desc", "page_type": "search",
            "scenario": "PAGE_GLOBAL_SEARCH", "version": "2"
        }

        try:
            time.sleep(random.uniform(2, 5))
            response = self.session.get(search_url, headers=self.headers, params=params, timeout=15)
            
            if response.status_code == 403:
                print("❌ Shopee bloqueou o acesso (403 Forbidden).")
                return []
            
            dados = response.json()
            items = dados.get('items', [])
            return [f"https://shopee.com.br/product/{i['item_basic']['shopid']}/{i['item_basic']['itemid']}" 
                    for i in items if 'item_basic' in i]
        except Exception as e:
            print(f"❌ Erro na pesquisa Shopee: {e}")
            return []

    def capturar_dados(self, url):
        """Captura detalhes, valida nicho e nota mínima (4.5)."""
        shop_id, item_id = self.extrair_ids(url)
        if not shop_id or not item_id: return None

        api_url = f"https://shopee.com.br/api/v4/item/get?itemid={item_id}&shopid={shop_id}"

        try:
            time.sleep(random.uniform(1, 2))
            response = self.session.get(api_url, headers=self.headers, timeout=10)
            item = response.json().get('data')
            
            if item:
                nome = item.get('name')
                if not self._validar_nicho(nome):
                    print(f"🚫 Shopee Rejeitado (Fora do Nicho): {nome[:40]}...")
                    return None
                
                # Filtro de Qualidade: Nota mínima 4.5 para o novo público
                nota = item.get('item_rating', {}).get('rating_star', 0.0)
                if nota < 4.5:
                    print(f"📉 Shopee Rejeitado (Nota {round(nota,1)}): {nome[:40]}...")
                    return None

                # Lógica de Preços (Fator 100.000 da Shopee)
                p_atual = item.get('price') / 100000
                p_orig_raw = item.get('price_before_discount', 0) / 100000
                p_original = p_orig_raw if p_orig_raw > p_atual else p_atual / 0.7
                desc_val = int(((p_original - p_atual) / p_original) * 100)

                return {
                    'nome': nome,
                    'preco_atual': round(float(p_atual), 2),
                    'preco_original': round(float(p_original), 2),
                    'nota': round(nota, 1),
                    'desconto': f"{desc_val}%",
                    'imagem_url': f"https://down-br.img.sgrid.id/file/{item.get('image')}",
                    'url_original': f"https://shopee.com.br/product/{shop_id}/{item_id}",
                    'plataforma': 'shopee'
                }
        except Exception as e:
            print(f"❌ Erro Shopee Detail: {e}")
        return None

if __name__ == "__main__":
    scraper = ShopeeScraper()
    print("📡 Testando motor Shopee com Beleza Global...")
    links = scraper.pesquisar_produtos("ordinary niacinamide", limite=1)
    if links:
        print(f"✅ Link encontrado: {links[0]}")
    else:
        print("❌ Nenhum link retornado.")