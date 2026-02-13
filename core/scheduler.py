import random
from datetime import datetime

class SearchScheduler:
    def __init__(self, lista_fixa):
        self.lista_fixa = lista_fixa
        # Sementes ultra-enriquecidas para capturar o que há de mais viral no mundo da beleza
        self.trend_seeds = [
            # --- TIKTOK & SOCIAL TRENDS 2025 ---
            "tiktok viral skincare 2025",
            "trending k-beauty products 2025",
            "tiktok made me buy it beauty",
            "viral makeup tiktok trend",
            "best selling k-beauty ali choice",
            "glass skin routine items viral",
            "skincare trends 2025 tiktok",
            "clean girl aesthetic skincare",
            "strawberry makeup trend products",
            "mob wife aesthetic makeup makeup",
            "morning skincare routine viral",
            "night skincare routine viral",
            
            # --- INGREDIENTES VIRAIS & SOLUÇÕES ---
            "snail mucin essence deals",
            "centella asiatica serum trend",
            "anua heartleaf 77 viral",
            "rice toner skin glowing",
            "retinol for beginners viral",
            "vitamin c serum brightening ali",
            "niacinamide serum best seller",
            "panoxyl acne wash alternative",
            "dark spot correcting serum trend",
            "pore minimizing serum viral",
            
            # --- CATEGORIAS DE ALTA CONVERSÃO ---
            "korean sunscreen viral 2025",
            "sunscreen stick k-beauty",
            "double cleansing oil trend",
            "cleansing balm viral",
            "pimple patch cute shapes",
            "under eye patches viral",
            "lip sleeping mask laneige style",
            "korean lip tint glasting",
            "cushion foundation high coverage",
            "makeup brush set viral tiktok",
            
            # --- HAIRCARE & BODY (EXPANSÃO) ---
            "mielle rosemary oil hair growth",
            "scalp massager viral",
            "hair oiling routine products",
            "k18 hair mask alternative",
            "olaplex style hair repair",
            "body care viral tiktok 2025",
            "sol de janeiro dupe spray",
            "keratosis pilaris treatment skin",
            
            # --- LUXURY DUPES & TECH ---
            "luxury skincare dupes aliexpress",
            "rare beauty dupe blush",
            "dyson airwrap alternative ali",
            "red light therapy mask facial",
            "microcurrent device facial viral",
            "eyelash growth serum viral"
        ]

    def definir_proximo_termo(self):
        """
        Alterna entre um produto específico e uma busca de tendência.
        70% produtos específicos (foco em conversão)
        30% termos virais (foco em descoberta e novos públicos)
        """
        if random.random() < 0.30:
            return random.choice(self.trend_seeds), "TREND_DISCOVERY"
        return random.choice(self.lista_fixa), "FIXED_MATCH"

    def calcular_proxima_pausa(self):
        """
        Calcula o tempo de espera baseado na hora do dia para mimetizar comportamento humano
        e otimizar o engajamento no Telegram.
        """
        hora_atual = datetime.now().hour
        
        # Madrugada (01h às 07h): Atividade mínima para evitar detecção e spam
        if 1 <= hora_atual <= 7:
            return random.randint(60, 120)
        
        # Horários de Pico (11h às 14h / 18h às 22h): Maior frequência de postagens
        if (11 <= hora_atual <= 14) or (18 <= hora_atual <= 22):
            return random.randint(15, 30)
            
        # Horário Comercial / Normal
        return random.randint(30, 50)