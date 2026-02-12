import os
from dotenv import load_dotenv

load_dotenv()

class LinkConverter:
    def __init__(self):
        # Carrega os IDs essenciais do .env
        self.shopee_id = os.getenv('SHOPEE_AFFILIATE_ID')
        self.ali_tracking_id = os.getenv('ALI_TRACKING_ID')

    def limpar_url(self, url):
        """Remove parâmetros de rastreio de outros afiliados ou sujeira da URL."""
        if "?" in url:
            return url.split("?")[0]
        return url

    def converter_shopee(self, url_original):
        """
        Gera o DeepLink da Shopee usando a estrutura Universal Link.
        Isso força o aplicativo a abrir, o que aumenta a conversão.
        """
        url_limpa = self.limpar_url(url_original)
        # Formato manual que funciona mesmo sem API Key aprovada
        return f"https://shope.ee/universal-link?url={url_limpa}&af_siteid={self.shopee_id}&af_sub_siteid=bot_telegram"

    def converter_ali(self, url_original):
        """
        Gera o Link do AliExpress com o teu Tracking ID.
        Nota: A API oficial gera links curtos (s.click), mas este formato manual 
        é infalível e garante a comissão via Tracking ID se a API falhar.
        """
        url_limpa = self.limpar_url(url_original)
        # Formato de Redirecionamento com Tracking
        return f"{url_limpa}?aff_platform=true&aff_trace_key=&af=&cv=&cn=&dp=&trackingId={self.ali_tracking_id}"

    def identificar_e_converter(self, url):
        """Roteador inteligente: identifica a loja e chama o conversor certo."""
        if 'shopee.com' in url or 'shope.ee' in url:
            return self.converter_shopee(url)
        elif 'aliexpress.com' in url:
            return self.converter_ali(url)
        return url

# Teste rápido se rodares este arquivo sozinho
if __name__ == "__main__":
    conv = LinkConverter()
    print("--- Teste de Conversão ---")
    print(f"AliExpress: {conv.converter_ali('https://pt.aliexpress.com/item/1005007424613573.html?pdp_npi=4%40dis%21BRL%21119.12%2138.48%21%21%21146.83%2147.43%21%402141292c17709013214564117dab1c%2112000040706679950%21affd%21%21%21%3Fspm%3D0._cps_dada.0.0.51ad42f6aQD1Dk&scm=null&pvid=null&gatewayAdapt=glo2bra')}")
    # print(f"Shopee: {conv.converter_shopee('https://shopee.com.br/produto-exemplo')}")