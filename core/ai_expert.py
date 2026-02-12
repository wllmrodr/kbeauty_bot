import requests
import json
import time
import os
import re
import random
from dotenv import load_dotenv

# Carrega as variáveis de ambiente (.env)
load_dotenv()

class AIExpert:
    def __init__(self):
        """
        Especialista em IA focado em copywriting de alto impacto para o nicho de Beleza Global.
        Gera posts curtos (4-5 linhas) com formatação HTML segura para o Telegram.
        """
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = "gemini-2.5-flash-preview-09-2025"
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        
        # PROMPT ESTRATÉGICO: Define a personalidade e as regras de formatação HTML
        self.system_prompt = (
            "Você é uma autoridade em estética e curadoria de cosméticos globais. "
            "Sua especialidade abrange desde o K-Beauty viral até dermocosméticos de luxo e farmácia. "
            "REGRAS ABSOLUTAS DE POSTAGEM: "
            "1. O post deve ter EXATAMENTE entre 4 e 5 linhas de texto. "
            "2. LINHA 1: Título chamativo com emoji (Foque no desejo ou solução). "
            "3. LINHA 2 (OBRIGATÓRIA): ⭐ Avaliação: [nota]/5.0 "
            "   - Use rigorosamente a nota fornecida. Não invente valores. "
            "4. LINHA 3: O segredo ou benefício principal (Ex: Efeito Glass Skin, Hidratação Profunda). "
            "5. LINHA 4: Preço e Desconto em negrito (Ex: <b>Apenas R$ 45,90 (40% OFF)</b>). "
            "6. FORMATAÇÃO: Use APENAS tags HTML <b> e <i>. "
            "7. PROIBIDO: Não use asteriscos (**), underscores (_) ou links/URLs no texto."
        )

    def _chamar_api_com_retry(self, user_query):
        """Chamada à API Gemini com sistema de retentativa exponencial em caso de falha."""
        if not self.api_key:
            print("❌ ERRO: GEMINI_API_KEY não encontrada no .env")
            return None

        payload = {
            "contents": [{"parts": [{"text": user_query}]}],
            "systemInstruction": {"parts": [{"text": self.system_prompt}]}
        }
        
        delays = [1, 2, 4]
        for delay in delays:
            try:
                response = requests.post(self.url, json=payload, timeout=30)
                if response.status_code == 200:
                    result = response.json()
                    texto = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', "")
                    return texto.strip()
                else:
                    print(f"⚠️ Aviso Gemini (Status {response.status_code}): {response.text}")
                    time.sleep(delay)
            except Exception as e:
                print(f"❌ Falha de conexão com a IA: {e}")
                time.sleep(delay)
        return None

    def gerar_legenda_persuasiva(self, dados_produto):
        """
        Solicita a legenda à IA e aplica uma camada de validação para garantir a integridade dos dados.
        """
        nota_real = str(dados_produto['nota'])
        prompt_usuario = (
            f"Gere um post HTML curto para o Telegram.\n"
            f"Produto: {dados_produto['nome']}\n"
            f"Preço: R$ {dados_produto['preco_atual']}\n"
            f"Desconto: {dados_produto['desconto']}\n"
            f"Nota: {nota_real}\n\n"
            f"Lembre-se: A segunda linha deve ser rigorosamente: ⭐ Avaliação: {nota_real}/5.0"
        )

        legenda_ai = self._chamar_api_com_retry(prompt_usuario)
        
        if legenda_ai:
            # CAMADA DE SEGURANÇA: Garante que a nota não foi 'alucinada' pela IA
            padrao_nota = r"⭐ Avaliação: \d+\.?\d*/5\.0"
            nota_correta = f"⭐ Avaliação: {nota_real}/5.0"
            
            if re.search(padrao_nota, legenda_ai):
                legenda_ai = re.sub(padrao_nota, nota_correta, legenda_ai)
            else:
                # Se a IA esqueceu a linha de nota, inserimos manualmente
                linhas = legenda_ai.split('\n')
                if len(linhas) > 1:
                    linhas.insert(1, nota_correta)
                    legenda_ai = '\n'.join(linhas)

            print(f"📝 IA: Legenda gerada com sucesso para nicho Global.")
            return legenda_ai
        
        return self._gerar_template_seguranca(dados_produto)

    def _gerar_template_seguranca(self, dados):
        """Template reserva compacto para casos de indisponibilidade da API."""
        return (
            f"✨ <b>{dados['nome'][:50]}...</b>\n"
            f"⭐ Avaliação: {dados['nota']}/5.0\n"
            f"🌸 Aproveite esta oferta com {dados['desconto']} OFF!\n"
            f"💰 <b>Por apenas: R$ {dados['preco_atual']}</b>"
        )

if __name__ == "__main__":
    # Teste rápido de sanidade
    expert = AIExpert()
    teste = {
        'nome': 'La Roche-Posay Cicaplast Baume B5+',
        'preco_atual': 64.90,
        'desconto': '30%',
        'nota': 4.8
    }
    print("🤖 Testando Geração de Legenda Global...")
    print("-" * 30)
    print(expert.gerar_legenda_persuasiva(teste))