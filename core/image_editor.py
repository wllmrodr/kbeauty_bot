from PIL import Image
import requests
from io import BytesIO
import os

class ImageEditor:
    def __init__(self):
        """
        Responsável por manipular as imagens antes de postar.
        Aplica o selo de autenticidade/qualidade no canto inferior direito.
        """
        # Caminho onde guardaste o selo
        self.caminho_selo = "assets/SELO.png"

    def aplicar_selo(self, url_imagem_original):
        """
        Baixa a imagem do produto, cola o selo e retorna os bytes da nova imagem.
        Se der erro, retorna a URL original para não travar o post.
        """
        try:
            # 1. Baixar a imagem original do e-commerce
            response = requests.get(url_imagem_original, timeout=10)
            if response.status_code != 200:
                print("⚠️ Falha ao baixar imagem para edição. Usando original.")
                return url_imagem_original

            # Abre a imagem baixada
            img_produto = Image.open(BytesIO(response.content)).convert("RGBA")
            
            # 2. Verificar se o arquivo do selo existe
            if not os.path.exists(self.caminho_selo):
                print(f"⚠️ Selo não encontrado em '{self.caminho_selo}'. Usando original.")
                return url_imagem_original

            img_selo = Image.open(self.caminho_selo).convert("RGBA")

            # 3. Calcular Tamanho do Selo (Proporção de 28% da largura do produto)
            # Isso garante que o selo fique visível mas não tape o produto
            largura_base, altura_base = img_produto.size
            proporcao = 0.28 
            largura_selo = int(largura_base * proporcao)
            
            # Manter a proporção (aspect ratio) do selo
            fator_escala = largura_selo / float(img_selo.size[0])
            altura_selo = int(img_selo.size[1] * fator_escala)
            
            # Redimensiona o selo com alta qualidade
            img_selo = img_selo.resize((largura_selo, altura_selo), Image.Resampling.LANCZOS)

            # 4. Calcular Posição (Canto Inferior Direito com Margem de 4%)
            margem_x = int(largura_base * 0.04) 
            margem_y = int(altura_base * 0.04)
            
            pos_x = largura_base - largura_selo - margem_x
            pos_y = altura_base - altura_selo - margem_y

            # 5. Colar o Selo (Overlay)
            # O terceiro argumento é a máscara (alpha) para transparência funcionar
            img_produto.paste(img_selo, (pos_x, pos_y), img_selo)

            # 6. Salvar em memória (Buffer) para enviar sem salvar no disco
            output_buffer = BytesIO()
            # Convertemos para RGB e salvamos como JPEG (formato padrão do Telegram)
            img_produto.convert("RGB").save(output_buffer, format="JPEG", quality=95)
            output_buffer.seek(0) # Volta o ponteiro para o início do arquivo

            return output_buffer

        except Exception as e:
            print(f"❌ Erro no processamento de imagem: {e}")
            return url_imagem_original # Fallback seguro