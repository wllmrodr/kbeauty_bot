import os
from supabase import create_client, Client
from dotenv import load_dotenv

# Carrega as variáveis do ficheiro .env
load_dotenv()

class DatabaseManager:
    def __init__(self):
        """
        Inicializa o cliente do Supabase usando as credenciais do .env.
        """
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            raise ValueError("❌ Erro: SUPABASE_URL ou SUPABASE_KEY não encontradas no .env")

        # Cria a conexão oficial
        self.supabase: Client = create_client(url, key)

    def produto_ja_existe(self, url_original):
        """
        Verifica na tabela 'produtos' se o link já foi processado.
        Evita que o bot poste a mesma oferta várias vezes (anti-spam).
        """
        try:
            # Faz um SELECT simples filtrando pela URL original
            query = self.supabase.table("produtos").select("id").eq("url_original", url_original).execute()
            return len(query.data) > 0
        except Exception as e:
            print(f"⚠️ Erro ao consultar o banco: {e}")
            return False

    def salvar_produto(self, dados_produto):
        """
        Insere um novo registo de produto na tabela.
        dados_produto: dicionário com nome, preco_atual, url_afiliado, etc.
        """
        try:
            response = self.supabase.table("produtos").insert(dados_produto).execute()
            print(f"✅ Produto guardado na memória: {dados_produto.get('nome')}")
            return response.data
        except Exception as e:
            print(f"❌ Erro ao guardar no Supabase: {e}")
            return None

# --- BLOCO DE TESTE DE CONEXÃO ---
if __name__ == "__main__":
    print("📡 Iniciando teste de conexão com o Supabase...")
    try:
        db = DatabaseManager()
        
        # Teste 1: Tentar listar a tabela (verifica se as chaves são válidas)
        # Nota: Se a tabela 'produtos' ainda não existir, este teste dará erro de 'relation not found'
        teste_query = db.supabase.table("produtos").select("*").limit(1).execute()
        
        print("✅ SUCESSO! O bot conseguiu comunicar com o banco de dados.")
        print(f"📡 Status: Ligado a {os.getenv('SUPABASE_URL')}")
        
    except Exception as e:
        print("\n❌ FALHA NA CONEXÃO")
        print(f"Erro detalhado: {e}")
        print("\n💡 Dicas do Sócio:")
        print("1. Garante que instalaste a biblioteca: 'python -m pip install supabase'")
        print("2. Verifica se já criaste a tabela 'produtos' no SQL Editor do Supabase.")
        print("3. Confirma se a SUPABASE_KEY no .env é a 'service_role' (secret).")