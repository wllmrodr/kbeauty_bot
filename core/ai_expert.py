import requests
import json
import time
import os
import re
from dotenv import load_dotenv

load_dotenv()

class AIExpert:
    def __init__(self):
        """
        IA configurada para layout visual limpo e profissional.
        Focada em exibir o nome COMPLETO e garantir os gatilhos de desconto.
        """
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = "gemini-2.5-flash-preview-09-2025"
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        
        # Prompt ultra-estrito para evitar abreviações e garantir a estrutura
        self.system_prompt = (
            "Você é um bot especialista em curadoria de beleza. Crie posts elegantes. "
            "REGRAS DE OURO: "
            "1. Título: Use o nome COMPLETO do produto fornecido. NUNCA use '...' ou abrevie. "
            "2. Estrutura: Título, Avaliação, Benefício, Preço. "
            "3. Use linhas vazias entre os blocos para respiro visual. "
            "4. Use APENAS <b> e <i> HTML. "
            "5. NUNCA coloque links ou rodapés de desconto, o sistema fará isso automaticamente."
        )

    def _chamar_api_com_retry(self, user_query):
        if not self.api_key: return None
        payload = { "contents": [{"parts": [{"text": user_query}]}], "systemInstruction": {"parts": [{"text": self.system_prompt}]} }
        
        for delay in [1, 2, 4]:
            try:
                response = requests.post(self.url, json=payload, timeout=30)
                if response.status_code == 200:
                    return response.json().get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', "").strip()
                time.sleep(delay)
            except: time.sleep(delay)
        return None

    def gerar_legenda_persuasiva(self, dados_produto):
        # Solicitamos o texto à IA focando apenas na parte criativa
        prompt = (
            f"Descreva este produto de forma luxuosa:\n"
            f"Nome: {dados_produto['nome']}\n"
            f"Preço: R$ {dados_produto['preco_atual']}\n"
            f"Desconto: {dados_produto['desconto']}\n"
            f"Nota: {dados_produto['nota']}/5.0"
        )
        
        texto_ai = self._chamar_api_com_retry(prompt)
        
        # Se a IA falhar ou demorar, usamos o nosso template de segurança (sempre completo)
        if not texto_ai:
            texto_ai = self._gerar_template_seguranca(dados_produto)

        # --- PROCESSAMENTO FINAL OBRIGATÓRIO (Independente da IA) ---
        
        # 1. Garantia de Título Completo (Se a IA cortou, nós restauramos)
        nome_completo = f"✨ <b>{dados_produto['nome']}</b>"
        linhas = texto_ai.split('\n')
        if len(linhas) > 0:
            linhas[0] = nome_completo # Força a primeira linha a ser o título real
        
        # 2. Garantia de Nota Correta
        nota_fixa = f"⭐ Avaliação: {dados_produto['nota']}/5.0"
        nota_substituida = False
        for i, linha in enumerate(linhas):
            if "Avaliação:" in linha or "⭐" in linha:
                linhas[i] = nota_fixa
                nota_substituida = True
                break
        if not nota_substituida and len(linhas) > 1:
            linhas.insert(2, nota_fixa)

        # 3. Montagem Final com o Rodapé de Desconto FIXO
        texto_final = "\n".join(linhas).strip()
        
        # Adiciona o rodapé de descontos que você pediu de forma mandatória
        footer = "\n\n<i>*Preço pode cair com Moedas ou Welcome Deal!</i>"
        
        # Verifica se já não existe para não duplicar, e anexa
        if "Welcome Deal" not in texto_final:
            texto_final += footer

        return texto_final

    def _gerar_template_seguranca(self, dados):
        """Template reserva caso a IA não responda a tempo."""
        return (
            f"✨ <b>{dados['nome']}</b>\n\n"
            f"⭐ Avaliação: {dados['nota']}/5.0\n"
            f"🌸 Oportunidade Global Beauty com {dados['desconto']} OFF!\n\n"
            f"💰 <b>Apenas: R$ {dados['preco_atual']}</b>"
        )