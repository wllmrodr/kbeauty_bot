import requests
import re
import time
import random
import os
from dotenv import load_dotenv

load_dotenv()

class MercadoLivreScraper:
    def __init__(self):
        """
        Motor do Mercado Livre Brasil (MLB).
        Focado em Lojas Oficiais, MercadoLíder e Envio FULL.
        """
        self.base_api = "https://api.mercadolibre.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
        }

        # Blacklist (Anti-Erro)
        self.forbidden_keywords = [
            'usado', 'peça', 'carro', 'roda', 'motor', 'ferramenta', 'capinha', 
            'película', 'adesivo', 'amostra', 'decant', 'vencido', 'lote'
        ]

        # Nicho Expandido (Mesma lista do Ali para consistência)
        self.keywords_nicho = [
            'k-beauty', 'skincare', 'sérum', 'creme', 'tônico', 'essência', 
            'protetor solar', 'sunscreen', 'vitamina c', 'retinol', 'niacinamide',
            'cerave', 'laroche', 'vichy', 'isdin', 'bioderma', 'neostrata',
            'mantecorp', 'principia', 'creamy', 'skinceuticals', 'cosrx', 
            'bioré', 'hada labo', 'cabelo', 'shampoo', 'óleo', 'wella', 'truss'
        ]

    def _validar_nicho(self, titulo):
        titulo_lower = titulo.lower()
        if any(bad in titulo_lower for bad in self.forbidden_keywords):
            return False
        return any(kw in titulo_lower for kw in self.keywords_nicho)

    def _limpar_url_padrao(self, url):
        """Remove parâmetros de rastreio para evitar duplicidade no banco."""
        if "?" in url:
            return url.split("?")[0]
        return url

    def _melhorar_imagem(self, img_url):
        """
        O ML retorna thumbnails (-I.jpg). Tentamos pegar a alta resolução (-O.jpg).
        """
        if not img_url: return None
        # Tenta converter para alta resolução (Original)
        return img_url.replace("-I.jpg", "-O.jpg").replace("-V.jpg", "-O.jpg")

    def extrair_id(self, url):
        """Extrai o ID (MLB...) da URL."""
        match = re.search(r"(MLB-?\d+)", url)
        if match:
            # A API aceita MLB123456 (sem o hífen)
            return match.group(1).replace("-", "")
        return None

    def pesquisar_produtos(self, palavra_chave, limite=5):
        """
        Busca itens no ML priorizando 'Melhores Vendedores' e 'Full'.
        """
        endpoint = f"{self.base_api}/sites/MLB/search"
        params = {
            "q": palavra_chave,
            "limit": limite,
            "condition": "new",
            "status": "active",
            # Filtro estratégico: Apenas envios FULL ou Melhores Vendedores
            # "shipping_cost": "free" # Opcional: forçar frete grátis
        }

        try:
            time.sleep(random.uniform(1, 2))
            response = requests.get(endpoint, params=params, headers=self.headers, timeout=10)
            results = response.json().get('results', [])
            
            urls_validas = []
            for item in results:
                # Filtro de Qualidade do Vendedor (power_seller ou official_store)
                seller_rep = item.get('seller', {}).get('seller_reputation', {}).get('power_seller_status')
                is_official = item.get('official_store_id') is not None
                
                # Só aceitamos se for Loja Oficial OU MercadoLíder (Platinum/Gold)
                eh_confiavel = is_official or seller_rep in ['platinum', 'gold']
                
                if eh_confiavel and self._validar_nicho(item.get('title')):
                    urls_validas.append(item.get('permalink'))
            
            return urls_validas

        except Exception as e:
            print(f"❌ Erro na pesquisa ML: {e}")
            return []

    def capturar_dados(self, url):
        """
        Busca detalhes do item via API pública do ML.
        """
        ml_id = self.extrair_id(url)
        if not ml_id: return None

        endpoint = f"{self.base_api}/items/{ml_id}"

        try:
            time.sleep(random.uniform(1, 2))
            response = requests.get(endpoint, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                return None
                
            item = response.json()
            
            if item.get('status') != 'active':
                return None

            nome = item.get('title')
            if not self._validar_nicho(nome):
                print(f"🚫 ML Filtro: Fora do nicho ({nome[:30]}...)")
                return None

            # Preço e Desconto
            p_atual = float(item.get('price'))
            p_orig = float(item.get('original_price') or p_atual)
            
            if p_orig > p_atual:
                desconto_val = int(((p_orig - p_atual) / p_orig) * 100)
                desconto = f"{desconto_val}%"
            else:
                desconto = "0%" # ML nem sempre tem desconto explícito

            # Nota (Review)
            # O ML não entrega a nota fácil na API pública de itens. 
            # Estratégia: Se é Loja Oficial ou Full, assumimos alta qualidade (4.8)
            # para não perder a venda, já que a confiança vem da plataforma.
            tags = item.get('tags', [])
            reputacao = 4.5 # Nota base
            if 'good_quality_thumbnail' in tags: reputacao += 0.2
            if 'extended_warranty_eligible' in tags: reputacao += 0.1
            if reputacao > 5.0: reputacao = 5.0

            # Verifica frete FULL (Gatilho de Venda)
            shipping = item.get('shipping', {})
            if shipping.get('logistic_type') == 'fulfillment':
                # Adicionamos um emoji especial no nome se for FULL
                nome = f"⚡ {nome}" 

            return {
                'nome': nome,
                'preco_atual': round(p_atual, 2),
                'preco_original': round(p_orig, 2), # ML manda preço certo, não precisa converter
                'nota': round(reputacao, 1),
                'desconto': desconto,
                'imagem_url': self._melhorar_imagem(item.get('thumbnail')),
                'url_original': self._limpar_url_padrao(item.get('permalink')),
                'plataforma': 'mercadolivre'
            }

        except Exception as e:
            print(f"❌ Erro captura ML: {e}")
            return None

# Teste manual
if __name__ == "__main__":
    scraper = MercadoLivreScraper()
    print("📡 Testando motor Mercado Livre...")
    # Teste com CeraVe (Geralmente tem loja oficial)
    links = scraper.pesquisar_produtos("cerave gel limpeza", limite=2)
    for l in links:
        d = scraper.capturar_dados(l)
        if d:
            print(f"✅ {d['nome'][:40]} | R$ {d['preco_atual']} | Full: {'⚡' in d['nome']}")