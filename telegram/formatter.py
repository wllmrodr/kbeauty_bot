class PostFormatter:
    """
    Garante que o layout da mensagem no Telegram seja perfeito e padronizado.
    Agora permite mais linhas para suportar o visual espaçado e o rodapé.
    """
    @staticmethod
    def limpar_html(texto):
        """Remove tags HTML não suportadas pelo Telegram."""
        # Mantemos apenas o essencial para o visual premium
        texto = texto.replace('<br>', '\n').replace('</br>', '\n')
        return texto

    @staticmethod
    def preparar_legenda(legenda_ai, nota_real):
        """
        Padroniza a avaliação e garante que o texto final esteja pronto.
        Removido o limite restrito de 6 linhas para permitir o respiro visual.
        """
        # Aceitamos até 15 linhas para garantir que o título longo + espaços + rodapé caibam
        linhas = legenda_ai.split('\n')
        final = "\n".join(linhas[:15]) 
        
        return final.strip()