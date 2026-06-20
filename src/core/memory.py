"""
Memória Hierárquica do L.U.C.K.E.D
===================================

Implementa 5 tipos de memória:
- Memória de Trabalho (curto prazo)
- Memória Episódica (médio prazo)
- Memória Semântica (longo prazo)
- Memória Procedural (como fazer tarefas)
- Memória Emocional (registro de interações)

Todas as memórias são persistidas em disco e indexadas vetorialmente.
"""

import json
import gzip
import os
import hashlib
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import OrderedDict


class MemoriaBase:
    """Classe base para todos os tipos de memória."""
    
    def __init__(self, caminho_base: str, nome: str):
        self.caminho_base = caminho_base
        self.nome = nome
        self.caminho_arquivo = os.path.join(caminho_base, f"{nome}.json.gz")
        self.dados = {}
        self.carregar()
    
    def salvar(self):
        """Persiste a memória em disco com compressão gzip."""
        os.makedirs(os.path.dirname(self.caminho_arquivo), exist_ok=True)
        with gzip.open(self.caminho_arquivo, 'wt', encoding='utf-8') as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=2)
    
    def carregar(self):
        """Carrega a memória do disco."""
        if os.path.exists(self.caminho_arquivo):
            try:
                with gzip.open(self.caminho_arquivo, 'rt', encoding='utf-8') as f:
                    self.dados = json.load(f)
            except Exception:
                self.dados = {}
        else:
            self.dados = {}
    
    def gerar_id(self, conteudo: str) -> str:
        """Gera um ID único baseado no conteúdo."""
        return hashlib.sha256(conteudo.encode()).hexdigest()[:16]


class MemoriaTrabalho(MemoriaBase):
    """
    Memória de Trabalho (Curto Prazo)
    ==================================
    Mantém o contexto imediato da conversa usando uma estrutura LRU
    (Least Recently Used) com capacidade limitada.
    """
    
    def __init__(self, caminho_base: str, capacidade: int = 100):
        super().__init__(caminho_base, "memoria_trabalho")
        self.capacidade = capacidade
        self.fila = OrderedDict()
        
        # Restaurar fila dos dados persistidos
        if 'fila' in self.dados:
            for item in self.dados['fila']:
                self.fila[item['id']] = item
    
    def adicionar(self, entrada: str, resposta: str, metadata: Dict = None):
        """Adiciona uma interação à memória de trabalho."""
        id_interacao = self.gerar_id(entrada + resposta)
        
        item = {
            'id': id_interacao,
            'entrada': entrada,
            'resposta': resposta,
            'metadata': metadata or {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Remove o mais antigo se exceder capacidade
        if len(self.fila) >= self.capacidade:
            self.fila.popitem(last=False)
        
        self.fila[id_interacao] = item
        self.dados['fila'] = list(self.fila.values())
        self.salvar()
        
        return id_interacao
    
    def obter_contexto(self, n_ultimas: int = 10) -> List[Dict]:
        """Obtém as N últimas interações para contexto."""
        items = list(self.fila.values())[-n_ultimas:]
        return items
    
    def limpar(self):
        """Limpa a memória de trabalho."""
        self.fila.clear()
        self.dados['fila'] = []
        self.salvar()


class MemoriaEpisodica(MemoriaBase):
    """
    Memória Episódica (Médio Prazo)
    =================================
    Armazena eventos e conversas recentes com marcação temporal.
    Usada para recuperar informações de sessões anteriores.
    """
    
    def __init__(self, caminho_base: str):
        super().__init__(caminho_base, "memoria_episodica")
        self.eventos = []
        
        if 'eventos' in self.dados:
            self.eventos = self.dados['eventos']
    
    def registrar_evento(self, tipo: str, conteudo: str, metadata: Dict = None):
        """Registra um evento na memória episódica."""
        evento = {
            'id': self.gerar_id(conteudo + str(datetime.now())),
            'tipo': tipo,  # 'conversa', 'aprendizado', 'descoberta', etc.
            'conteudo': conteudo,
            'metadata': metadata or {},
            'timestamp': datetime.now().isoformat(),
            'importancia': metadata.get('importancia', 1.0) if metadata else 1.0
        }
        
        self.eventos.append(evento)
        self.dados['eventos'] = self.eventos
        self.salvar()
        
        return evento['id']
    
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> List[Dict]:
        """Busca eventos em um período específico."""
        resultados = []
        for evento in self.eventos:
            ts = datetime.fromisoformat(evento['timestamp'])
            if inicio <= ts <= fim:
                resultados.append(evento)
        return resultados
    
    def buscar_por_tipo(self, tipo: str) -> List[Dict]:
        """Busca eventos por tipo."""
        return [e for e in self.eventos if e['tipo'] == tipo]
    
    def consolidar(self, dias: int = 7):
        """
        Consolida eventos antigos (mais de N dias) para economizar espaço.
        Eventos consolidados são resumidos e movidos para memória semântica.
        """
        cutoff = datetime.now()
        from datetime import timedelta
        cutoff = cutoff - timedelta(days=dias)
        
        eventos_antigos = []
        eventos_novos = []
        
        for evento in self.eventos:
            ts = datetime.fromisoformat(evento['timestamp'])
            if ts < cutoff:
                eventos_antigos.append(evento)
            else:
                eventos_novos.append(evento)
        
        self.eventos = eventos_novos
        self.dados['eventos'] = self.eventos
        self.salvar()
        
        return eventos_antigos


class MemoriaSemantica(MemoriaBase):
    """
    Memória Semântica (Longo Prazo)
    =================================
    Armazena conhecimento factual consolidado em forma de grafo de conceitos.
    Cada conceito tem relações com outros conceitos.
    """
    
    def __init__(self, caminho_base: str):
        super().__init__(caminho_base, "memoria_semantica")
        self.conceitos = {}
        
        if 'conceitos' in self.dados:
            self.conceitos = self.dados['conceitos']
    
    def adicionar_conceito(self, nome: str, definicao: str, 
                          categoria: str = "geral", metadata: Dict = None):
        """Adiciona ou atualiza um conceito na memória semântica."""
        if nome not in self.conceitos:
            self.conceitos[nome] = {
                'nome': nome,
                'definicao': definicao,
                'categoria': categoria,
                'metadata': metadata or {},
                'relacoes': {},  # conceito -> tipo_de_relacao
                'exemplos': [],
                'ultima_atualizacao': datetime.now().isoformat(),
                'frequencia_acesso': 0
            }
        else:
            # Atualiza definição se for mais recente
            self.conceitos[nome]['definicao'] = definicao
            self.conceitos[nome]['ultima_atualizacao'] = datetime.now().isoformat()
        
        self.dados['conceitos'] = self.conceitos
        self.salvar()
    
    def adicionar_relacao(self, conceito_origem: str, conceito_destino: str, 
                         tipo_relacao: str):
        """Adiciona uma relação entre dois conceitos."""
        if conceito_origem in self.conceitos:
            if conceito_destino not in self.conceitos[conceito_origem]['relacoes']:
                self.conceitos[conceito_origem]['relacoes'][conceito_destino] = tipo_relacao
            self.dados['conceitos'] = self.conceitos
            self.salvar()
    
    def buscar_conceito(self, nome: str) -> Optional[Dict]:
        """Busca um conceito por nome."""
        if nome in self.conceitos:
            self.conceitos[nome]['frequencia_acesso'] += 1
            return self.conceitos[nome]
        return None
    
    def buscar_relacionados(self, nome: str, profundidade: int = 1) -> List[Dict]:
        """Busca conceitos relacionados recursivamente."""
        relacionados = []
        
        if nome not in self.conceitos:
            return relacionados
        
        conceito = self.conceitos[nome]
        
        for relacionado_nome in conceito['relacoes']:
            if relacionado_nome in self.conceitos:
                rel_info = {
                    'conceito': self.conceitos[relacionado_nome],
                    'tipo_relacao': conceito['relacoes'][relacionado_nome]
                }
                relacionados.append(rel_info)
                
                if profundidade > 1:
                    relacionados.extend(
                        self.buscar_relacionados(relacionado_nome, profundidade - 1)
                    )
        
        return relacionados
    
    def extrair_triplas(self) -> List[Tuple[str, str, str]]:
        """Extrai todas as triplas (sujeito, predicado, objeto) da memória."""
        triplas = []
        for conceito_nome, conceito in self.conceitos.items():
            for relacionado, tipo in conceito['relacoes'].items():
                triplas.append((conceito_nome, tipo, relacionado))
        return triplas


class MemoriaProcedural(MemoriaBase):
    """
    Memória Procedural
    ===================
    Armazena conhecimento sobre "como fazer" tarefas.
    Inclui procedimentos, algoritmos, padrões de código, etc.
    """
    
    def __init__(self, caminho_base: str):
        super().__init__(caminho_base, "memoria_procedural")
        self.procedimentos = {}
        
        if 'procedimentos' in self.dados:
            self.procedimentos = self.dados['procedimentos']
    
    def adicionar_procedimento(self, nome: str, passos: List[str], 
                              categoria: str = "geral", 
                              exemplos: List[str] = None):
        """Adiciona um procedimento à memória."""
        self.procedimentos[nome] = {
            'nome': nome,
            'passos': passos,
            'categoria': categoria,
            'exemplos': exemplos or [],
            'ultima_atualizacao': datetime.now().isoformat(),
            'vezes_usado': 0
        }
        
        self.dados['procedimentos'] = self.procedimentos
        self.salvar()
    
    def buscar_procedimento(self, nome: str) -> Optional[Dict]:
        """Busca um procedimento por nome."""
        if nome in self.procedimentos:
            self.procedimentos[nome]['vezes_usado'] += 1
            return self.procedimentos[nome]
        return None
    
    def buscar_por_categoria(self, categoria: str) -> List[Dict]:
        """Busca procedimentos por categoria."""
        return [p for p in self.procedimentos.values() 
                if p['categoria'] == categoria]


class MemoriaEmocional(MemoriaBase):
    """
    Memória Emocional
    ==================
    Registra interações e sentimentos do usuário.
    Usada para adaptar o tom e estilo das respostas.
    """
    
    def __init__(self, caminho_base: str):
        super().__init__(caminho_base, "memoria_emocional")
        self.registros = []
        self.perfil_usuario = {
            'tom_preferido': 'neutro',
            'complexidade_preferida': 'media',
            'topicos_interesse': [],
            'padroes_emocionais': {}
        }
        
        if 'registros' in self.dados:
            self.registros = self.dados['registros']
        if 'perfil_usuario' in self.dados:
            self.perfil_usuario.update(self.dados['perfil_usuario'])
    
    def registrar_interacao(self, entrada_usuario: str, resposta_ia: str,
                           sentimento_usuario: str = "neutro",
                           feedback: str = None):
        """Registra uma interação com informação emocional."""
        registro = {
            'id': self.gerar_id(entrada_usuario + str(datetime.now())),
            'entrada': entrada_usuario,
            'resposta': resposta_ia,
            'sentimento_usuario': sentimento_usuario,
            'feedback': feedback,
            'timestamp': datetime.now().isoformat()
        }
        
        self.registros.append(registro)
        self.dados['registros'] = self.registros
        self.salvar()
        
        # Atualiza perfil baseado no padrão
        self._atualizar_perfil()
    
    def _atualizar_perfil(self):
        """Atualiza o perfil do usuário baseado nos registros recentes."""
        if len(self.registros) < 5:
            return
        
        # Analisa últimos 50 registros
        recentes = self.registros[-50:]
        
        # Conta sentimentos
        sentimentos = {}
        for r in recentes:
            sent = r.get('sentimento_usuario', 'neutro')
            sentimentos[sent] = sentimentos.get(sent, 0) + 1
        
        # Determina tom preferido
        if sentimentos:
            tom_dominante = max(sentimentos, key=sentimentos.get)
            self.perfil_usuario['tom_preferido'] = tom_dominante
        
        self.dados['perfil_usuario'] = self.perfil_usuario
        self.salvar()
    
    def obter_perfil(self) -> Dict:
        """Retorna o perfil emocional do usuário."""
        return self.perfil_usuario
    
    def detectar_padrao(self, entrada: str) -> str:
        """Detecta padrão emocional baseado em entradas similares passadas."""
        # Implementação simplificada - pode ser expandida com análise de texto
        palavras_negativas = ['ruim', 'triste', 'ódio', 'não gosto', 'errado']
        palavras_positivas = ['bom', 'feliz', 'amo', 'gosto', 'certo', 'ótimo']
        
        entrada_lower = entrada.lower()
        
        score = 0
        for palavra in palavras_negativas:
            if palavra in entrada_lower:
                score -= 1
        for palavra in palavras_positivas:
            if palavra in entrada_lower:
                score += 1
        
        if score < 0:
            return "negativo"
        elif score > 0:
            return "positivo"
        return "neutro"


class SistemaMemoria:
    """
    Sistema de Memória Unificado do L.U.C.K.E.D
    ============================================
    Gerencia todas as memórias de forma integrada.
    """
    
    def __init__(self, caminho_base: str = "Memoria"):
        self.caminho_base = caminho_base
        
        # Inicializa todas as memórias
        self.trabalho = MemoriaTrabalho(caminho_base)
        self.episodica = MemoriaEpisodica(caminho_base)
        self.semantica = MemoriaSemantica(caminho_base)
        self.procedural = MemoriaProcedural(caminho_base)
        self.emocional = MemoriaEmocional(caminho_base)
    
    def adicionar_interacao(self, entrada: str, resposta: str, 
                           metadata: Dict = None):
        """Adiciona uma interação completa a todas as memórias relevantes."""
        # Memória de trabalho
        self.trabalho.adicionar(entrada, resposta, metadata)
        
        # Memória episódica
        self.episodica.registrar_evento('conversa', f"{entrada} -> {resposta}", metadata)
        
        # Memória emocional
        sentimento = self.emocional.detectar_padrao(entrada)
        self.emocional.registrar_interacao(entrada, resposta, sentimento)
    
    def extrair_conhecimento(self, texto: str, categoria: str = "geral"):
        """
        Extrai conhecimento de um texto e adiciona à memória semântica.
        Implementação básica - pode ser expandida com NLP avançado.
        """
        # Extração simples de conceitos (pode ser melhorada com NLP)
        palavras_chave = self._extrair_palavras_chave(texto)
        
        for palavra in palavras_chave:
            if len(palavra) > 3:  # Ignora palavras muito curtas
                self.semantica.adicionar_conceito(
                    nome=palavra,
                    definicao=f"Conceito extraído de contexto: {texto[:100]}...",
                    categoria=categoria
                )
    
    def _extrair_palavras_chave(self, texto: str) -> List[str]:
        """Extrai palavras-chave de um texto."""
        # Implementação simplificada
        import re
        palavras = re.findall(r'\b[a-zA-ZÀ-ÿ]{4,}\b', texto.lower())
        
        # Remove stopwords básicas
        stopwords = {'que', 'para', 'com', 'não', 'uma', 'sua', 'isto', 'isso', 'aquele'}
        return [p for p in palavras if p not in stopwords]
    
    def buscar_conhecimento(self, consulta: str) -> Dict:
        """
        Busca conhecimento relevante em todas as memórias.
        Retorna resultados integrados.
        """
        resultados = {
            'trabalho': self.trabalho.obter_contexto(5),
            'semantica': [],
            'procedural': [],
            'emocional': self.emocional.obter_perfil()
        }
        
        # Busca na memória semântica
        palavras = consulta.lower().split()
        for palavra in palavras:
            if len(palavra) > 3:
                conceito = self.semantica.buscar_conceito(palavra)
                if conceito:
                    resultados['semantica'].append(conceito)
        
        return resultados
    
    def consolidar_memorias(self):
        """Consolida memórias antigas para otimizar espaço."""
        # Consolida memória episódica
        eventos_antigos = self.episodica.consolidar(dias=7)
        
        # Move conhecimento importante para memória semântica
        for evento in eventos_antigos:
            if evento.get('importancia', 1.0) > 0.8:
                self.extrair_conhecimento(evento['conteudo'], 
                                         categoria=evento['tipo'])
    
    def obter_estatisticas(self) -> Dict:
        """Retorna estatísticas sobre o uso da memória."""
        return {
            'memoria_trabalho': {
                'itens': len(self.trabalho.fila),
                'capacidade': self.trabalho.capacidade
            },
            'memoria_episodica': {
                'eventos': len(self.episodica.eventos)
            },
            'memoria_semantica': {
                'conceitos': len(self.semantica.conceitos),
                'triplas': len(self.semantica.extrair_triplas())
            },
            'memoria_procedural': {
                'procedimentos': len(self.procedural.procedimentos)
            },
            'memoria_emocional': {
                'registros': len(self.emocional.registros)
            }
        }


# Instância global para uso
_sistema_memoria = None

def get_sistema_memoria(caminho_base: str = "Memoria") -> SistemaMemoria:
    """Retorna a instância singleton do sistema de memória."""
    global _sistema_memoria
    if _sistema_memoria is None:
        _sistema_memoria = SistemaMemoria(caminho_base)
    return _sistema_memoria
