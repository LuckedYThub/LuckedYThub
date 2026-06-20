"""
Motor de Raciocínio Cognitivo Avançado do L.U.C.K.E.D
======================================================

Implementa:
- Chain-of-Thought (CoT) com múltiplas camadas
- Tree-of-Thought (ToT) para explorar múltiplas soluções
- Self-Reflection para revisão automática
- Meta-cognição
- Raciocínio abdutivo, dedutivo e indutivo
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Callable
from datetime import datetime
import json


class Pensamento:
    """Representa um único pensamento no processo de raciocínio."""
    
    def __init__(self, conteudo: str, tipo: str = "geral", 
                 confianca: float = 1.0):
        self.conteudo = conteudo
        self.tipo = tipo  # 'premissa', 'inferencia', 'conclusao', 'duvida'
        self.confianca = confianca
        self.timestamp = datetime.now()
        self.antecessores = []
        self.filhos = []
    
    def to_dict(self) -> Dict:
        return {
            'conteudo': self.conteudo,
            'tipo': self.tipo,
            'confianca': self.confianca,
            'timestamp': self.timestamp.isoformat(),
            'antecessores': [p.conteudo for p in self.antecessores]
        }


class ChainOfThought:
    """
    Chain-of-Thought (Cadeia de Pensamento)
    ========================================
    Implementa raciocínio passo-a-passo com rastreamento completo.
    """
    
    def __init__(self):
        self.cadeia: List[Pensamento] = []
        self.conclusao: Optional[Pensamento] = None
    
    def adicionar_pensamento(self, conteudo: str, tipo: str = "geral",
                            confianca: float = 1.0) -> Pensamento:
        """Adiciona um pensamento à cadeia."""
        pensamento = Pensamento(conteudo, tipo, confianca)
        
        if self.cadeia:
            pensamento.antecessores = [self.cadeia[-1]]
            self.cadeia[-1].filhos.append(pensamento)
        
        self.cadeia.append(pensamento)
        return pensamento
    
    def obter_cadeia(self) -> List[Dict]:
        """Retorna a cadeia completa de pensamentos."""
        return [p.to_dict() for p in self.cadeia]
    
    def calcular_confianca_final(self) -> float:
        """Calcula a confiança média da cadeia."""
        if not self.cadeia:
            return 0.0
        return np.mean([p.confianca for p in self.cadeia])
    
    def revisar_cadeia(self) -> List[str]:
        """Revisa a cadeia em busca de inconsistências."""
        inconsistencias = []
        
        for i, pensamento in enumerate(self.cadeia):
            # Verifica se há contradições com pensamentos anteriores
            for j in range(i):
                anterior = self.cadeia[j]
                if self._detectar_contradicao(anterior.conteudo, pensamento.conteudo):
                    inconsistencias.append(
                        f"Pensamento {i} contradiz pensamento {j}: '{pensamento.conteudo}'"
                    )
        
        return inconsistencias
    
    def _detectar_contradicao(self, texto1: str, texto2: str) -> bool:
        """Detecta contradições simples entre dois textos."""
        # Implementação básica - pode ser expandida
        palavras_opostas = [
            ('sim', 'não'), ('verdadeiro', 'falso'), ('certo', 'errado'),
            ('maior', 'menor'), ('aumento', 'diminuição')
        ]
        
        texto1_lower = texto1.lower()
        texto2_lower = texto2.lower()
        
        for par in palavras_opostas:
            if par[0] in texto1_lower and par[1] in texto2_lower:
                return True
            if par[1] in texto1_lower and par[0] in texto2_lower:
                return True
        
        return False


class TreeOfThought:
    """
    Tree-of-Thought (Árvore de Pensamento)
    =======================================
    Explora múltiplos caminhos de raciocínio simultaneamente.
    """
    
    def __init__(self, problema: str):
        self.problema = problema
        self.raiz = Pensamento(problema, tipo="problema")
        self.folhas: List[Pensamento] = [self.raiz]
        self.solucoes: List[Pensamento] = []
    
    def expandir(self, pensamento: Pensamento, 
                 novas_ideias: List[str]) -> List[Pensamento]:
        """Expande um pensamento em múltiplas direções."""
        filhos = []
        
        for ideia in novas_ideias:
            filho = Pensamento(ideia, tipo="exploracao")
            filho.antecessores = [pensamento]
            pensamento.filhos.append(filho)
            filhos.append(filho)
        
        # Atualiza folhas
        if pensamento in self.folhas:
            self.folhas.remove(pensamento)
        self.folhas.extend(filhos)
        
        return filhos
    
    def avaliar_folha(self, pensamento: Pensamento, 
                     criterio: Callable[[str], float]) -> float:
        """Avalia uma folha usando um critério personalizado."""
        score = criterio(pensamento.conteudo)
        pensamento.confianca = score
        return score
    
    def podar(self, threshold: float = 0.3):
        """Remove ramos com baixa confiança."""
        folhas_para_remover = [f for f in self.folhas if f.confianca < threshold]
        for folha in folhas_para_remover:
            self.folhas.remove(folha)
    
    def selecionar_melhor(self) -> Optional[Pensamento]:
        """Seleciona o melhor caminho baseado na confiança."""
        if not self.folhas:
            return None
        
        melhor = max(self.folhas, key=lambda p: p.confianca)
        
        # Reconstrói o caminho até a raiz
        caminho = []
        atual = melhor
        while atual:
            caminho.append(atual)
            if atual.antecessores:
                atual = atual.antecessores[0]
            else:
                break
        
        return melhor
    
    def obter_arvore(self) -> Dict:
        """Retorna a árvore completa em formato serializável."""
        def serialize_node(node: Pensamento) -> Dict:
            return {
                'conteudo': node.conteudo,
                'tipo': node.tipo,
                'confianca': node.confianca,
                'filhos': [serialize_node(f) for f in node.filhos]
            }
        
        return serialize_node(self.raiz)


class SelfReflection:
    """
    Self-Reflection (Auto-reflexão)
    ================================
    Sistema que revisa e corrige suas próprias respostas.
    """
    
    def __init__(self):
        self.historico_reflexoes = []
    
    def refletir(self, resposta: str, contexto: str = "") -> Dict:
        """
        Realiza auto-reflexão sobre uma resposta.
        Retorna análise crítica e possíveis melhorias.
        """
        reflexao = {
            'resposta_original': resposta,
            'contexto': contexto,
            'pontos_fortes': [],
            'pontos_fracos': [],
            'suposicoes': [],
            'lacunas': [],
            'melhorias_sugeridas': [],
            'nivel_confianca': 0.5
        }
        
        # Análise de pontos fortes
        if len(resposta) > 100:
            reflexao['pontos_fortes'].append("Resposta detalhada e completa")
        if any(palavra in resposta.lower() for palavra in ['porque', 'portanto', 'assim']):
            reflexao['pontos_fortes'].append("Inclui justificativas lógicas")
        
        # Análise de pontos fracos
        if len(resposta) < 50:
            reflexao['pontos_fracos'].append("Resposta muito curta, pode ser incompleta")
        if 'talvez' in resposta.lower() or 'provavelmente' in resposta.lower():
            reflexao['pontos_fracos'].append("Contém incertezas explícitas")
        
        # Detecção de suposições
        frases_suposicao = [
            'assumindo que', 'considerando que', 'se', 
            'partindo do princípio', 'supondo que'
        ]
        for frase in frases_suposicao:
            if frase in resposta.lower():
                reflexao['suposicoes'].append(f"Identificada suposição: '{frase}'")
        
        # Identificação de lacunas
        if '?' in resposta:
            reflexao['lacunas'].append("Contém perguntas não respondidas")
        if 'etc' in resposta.lower() or '...' in resposta:
            reflexao['lacunas'].append("Indica informação incompleta")
        
        # Sugestões de melhoria
        if reflexao['pontos_fracos']:
            reflexao['melhorias_sugeridas'].append(
                "Endereçar os pontos fracos identificados"
            )
        if reflexao['lacunas']:
            reflexao['melhorias_sugeridas'].append(
                "Preencher as lacunas de informação"
            )
        if reflexao['suposicoes']:
            reflexao['melhorias_sugeridas'].append(
                "Validar ou explicitar as suposições feitas"
            )
        
        # Calcula nível de confiança
        score = 0.5
        score += len(reflexao['pontos_fortes']) * 0.1
        score -= len(reflexao['pontos_fracos']) * 0.1
        score -= len(reflexao['lacunas']) * 0.05
        reflexao['nivel_confianca'] = max(0.0, min(1.0, score))
        
        self.historico_reflexoes.append(reflexao)
        
        return reflexao
    
    def corrigir(self, resposta: str, reflexao: Dict) -> str:
        """
        Gera uma versão corrigida da resposta baseada na reflexão.
        """
        # Implementação simplificada
        resposta_corrigida = resposta
        
        # Se há muitas incertezas, tenta ser mais assertivo
        if 'talvez' in resposta.lower():
            resposta_corrigida = resposta_corrigida.replace('talvez', '')
        
        # Adiciona qualificadores se necessário
        if reflexao['nivel_confianca'] < 0.5:
            resposta_corrigida += "\n\nNota: Esta resposta tem nível de confiança baixo e deve ser verificada."
        
        return resposta_corrigida


class MetaCognicao:
    """
    Meta-cognição
    ==============
    Capacidade de pensar sobre o próprio processo de pensamento.
    """
    
    def __init__(self):
        self.monitor_processo = []
        self.metricas = {
            'tempo_medio_raciocinio': 0.0,
            'taxa_sucesso': 0.0,
            'complexidade_media': 0.0
        }
    
    def iniciar_monitoramento(self, tarefa: str, estrategia: str):
        """Inicia o monitoramento de um processo cognitivo."""
        registro = {
            'tarefa': tarefa,
            'estrategia': estrategia,
            'inicio': datetime.now(),
            'fim': None,
            'resultado': None,
            'passos': []
        }
        self.monitor_processo.append(registro)
        return registro
    
    def registrar_passo(self, registro: Dict, passo: str, 
                       dificuldade: float = 0.5):
        """Registra um passo no processo cognitivo."""
        registro['passos'].append({
            'descricao': passo,
            'dificuldade': dificuldade,
            'timestamp': datetime.now().isoformat()
        })
    
    def finalizar_monitoramento(self, registro: Dict, sucesso: bool):
        """Finaliza o monitoramento e atualiza métricas."""
        registro['fim'] = datetime.now()
        registro['resultado'] = 'sucesso' if sucesso else 'falha'
        
        # Atualiza métricas
        duracao = (registro['fim'] - registro['inicio']).total_seconds()
        
        n_registros = len([r for r in self.monitor_processo if r['fim'] is not None])
        if n_registros > 0:
            # Média móvel simples
            alpha = 0.1
            self.metricas['tempo_medio_raciocinio'] = (
                (1 - alpha) * self.metricas['tempo_medio_raciocinio'] + 
                alpha * duracao
            )
            
            sucessos = len([r for r in self.monitor_processo 
                          if r['resultado'] == 'sucesso'])
            self.metricas['taxa_sucesso'] = sucessos / n_registros
    
    def otimizar_estrategia(self, tarefa: str) -> str:
        """Sugere a melhor estratégia baseada em experiências passadas."""
        # Filtra registros similares
        registros_similares = [
            r for r in self.monitor_processo 
            if r['fim'] is not None and tarefa.lower() in r['tarefa'].lower()
        ]
        
        if not registros_similares:
            return "analise_logica"  # Estratégia padrão
        
        # Encontra estratégia com maior taxa de sucesso
        estrategias_sucesso = {}
        for registro in registros_similares:
            estrategia = registro['estrategia']
            if estrategia not in estrategias_sucesso:
                estrategias_sucesso[estrategia] = {'sucessos': 0, 'total': 0}
            estrategias_sucesso[estrategia]['total'] += 1
            if registro['resultado'] == 'sucesso':
                estrategias_sucesso[estrategia]['sucessos'] += 1
        
        melhor_estrategia = max(
            estrategias_sucesso.keys(),
            key=lambda e: estrategias_sucesso[e]['sucessos'] / estrategias_sucesso[e]['total']
        )
        
        return melhor_estrategia
    
    def obter_relatorio(self) -> Dict:
        """Gera relatório completo do processo cognitivo."""
        return {
            'metricas': self.metricas,
            'total_processos': len(self.monitor_processo),
            'processos_recentes': [
                {
                    'tarefa': r['tarefa'],
                    'estrategia': r['estrategia'],
                    'resultado': r['resultado'],
                    'passos': len(r['passos'])
                }
                for r in self.monitor_processo[-10:]
            ]
        }


class MotorRaciocinio:
    """
    Motor de Raciocínio Unificado do L.U.C.K.E.D
    =============================================
    Integra todos os sistemas de raciocínio.
    """
    
    def __init__(self):
        self.cot = ChainOfThought()
        self.tot: Optional[TreeOfThought] = None
        self.reflexao = SelfReflection()
        self.meta_cognicao = MetaCognicao()
        self.historico_raciocinios = []
    
    def raciocinar(self, problema: str, modo: str = "cot") -> Dict:
        """
        Executa raciocínio sobre um problema.
        
        Modos:
        - 'cot': Chain-of-Thought simples
        - 'tot': Tree-of-Thought para problemas complexos
        - 'reflexivo': Com auto-reflexão
        """
        inicio = datetime.now()
        
        if modo == "cot":
            resultado = self._raciocinio_cot(problema)
        elif modo == "tot":
            resultado = self._raciocinio_tot(problema)
        elif modo == "reflexivo":
            resultado = self._raciocinio_reflexivo(problema)
        else:
            resultado = self._raciocinio_cot(problema)
        
        fim = datetime.now()
        
        # Registra na meta-cognição
        self.meta_cognicao.iniciar_monitoramento(problema, modo)
        self.meta_cognicao.registrar_passo(
            self.meta_cognicao.monitor_processo[-1],
            f"Raciocínio completado em {(fim-inicio).total_seconds():.2f}s"
        )
        self.meta_cognicao.finalizar_monitoramento(
            self.meta_cognicao.monitor_processo[-1],
            sucesso=True
        )
        
        self.historico_raciocinios.append({
            'problema': problema,
            'modo': modo,
            'resultado': resultado,
            'timestamp': inicio.isoformat()
        })
        
        return resultado
    
    def _raciocinio_cot(self, problema: str) -> Dict:
        """Chain-of-Thought básico."""
        self.cot = ChainOfThought()
        
        # Passo 1: Entender o problema
        self.cot.adicionar_pensamento(
            f"Problema a resolver: {problema}",
            tipo="premissa"
        )
        
        # Passo 2: Decompor o problema
        sub_problemas = self._decompor_problema(problema)
        for sub in sub_problemas:
            self.cot.adicionar_pensamento(
                f"Sub-problema: {sub}",
                tipo="analise"
            )
        
        # Passo 3: Resolver cada sub-problema
        for i, sub in enumerate(sub_problemas):
            solucao = self._resolver_sub_problema(sub)
            self.cot.adicionar_pensamento(
                f"Solução para '{sub}': {solucao}",
                tipo="inferencia",
                confianca=0.8
            )
        
        # Passo 4: Sintetizar conclusão
        conclusao = self._sintetizar_solucao(sub_problemas, problema)
        self.cot.adicionar_pensamento(
            conclusao,
            tipo="conclusao",
            confianca=self.cot.calcular_confianca_final()
        )
        
        return {
            'cadeia': self.cot.obter_cadeia(),
            'conclusao': conclusao,
            'confianca': self.cot.calcular_confianca_final(),
            'inconsistencias': self.cot.revisar_cadeia()
        }
    
    def _raciocinio_tot(self, problema: str) -> Dict:
        """Tree-of-Thought para problemas complexos."""
        self.tot = TreeOfThought(problema)
        
        # Gera múltiplas abordagens iniciais
        abordagens = self._gerar_abordagens(problema)
        self.tot.expandir(self.tot.raiz, abordagens)
        
        # Expande cada abordagem
        for folha in list(self.tot.folhas):
            ideias = self._explorar_direcao(folha.conteudo)
            self.tot.expandir(folha, ideias)
        
        # Avalia e poda
        for folha in self.tot.folhas:
            self.tot.avaliar_folha(folha, lambda x: self._avaliar_solucao(x, problema))
        
        self.tot.podar(threshold=0.3)
        
        # Seleciona melhor solução
        melhor = self.tot.selecionar_melhor()
        
        return {
            'arvore': self.tot.obter_arvore(),
            'melhor_solucao': melhor.conteudo if melhor else None,
            'confianca': melhor.confianca if melhor else 0.0,
            'alternativas': [f.conteudo for f in self.tot.folhas[:3]]
        }
    
    def _raciocinio_reflexivo(self, problema: str) -> Dict:
        """Raciocínio com auto-reflexão."""
        # Primeiro raciocínio
        resultado_inicial = self._raciocinio_cot(problema)
        
        # Auto-reflexão
        reflexao = self.reflexao.refletir(
            resultado_inicial['conclusao'],
            problema
        )
        
        # Correção se necessário
        if reflexao['nivel_confianca'] < 0.7:
            conclusao_corrigida = self.reflexao.corrigir(
                resultado_inicial['conclusao'],
                reflexao
            )
            resultado_inicial['conclusao'] = conclusao_corrigida
            resultado_inicial['reflexao'] = reflexao
        
        return resultado_inicial
    
    def _decompor_problema(self, problema: str) -> List[str]:
        """Decompõe um problema em sub-problemas."""
        # Implementação simplificada
        # Em produção, usaria NLP avançado
        
        palavras_chave = problema.split()
        sub_problemas = []
        
        if len(palavras_chave) > 5:
            # Divide em partes
            meio = len(palavras_chave) // 2
            sub_problemas.append(" ".join(palavras_chave[:meio]))
            sub_problemas.append(" ".join(palavras_chave[meio:]))
        else:
            sub_problemas = [problema]
        
        return sub_problemas
    
    def _resolver_sub_problema(self, sub_problema: str) -> str:
        """Resolve um sub-problema individual."""
        # Placeholder - seria implementado com lógica específica
        return f"Análise de: {sub_problema}"
    
    def _sintetizar_solucao(self, sub_solucoes: List[str], 
                           problema_original: str) -> str:
        """Sintetiza uma solução final a partir das sub-soluções."""
        return f"Solução sintetizada para '{problema_original}' baseada em {len(sub_solucoes)} análises."
    
    def _gerar_abordagens(self, problema: str) -> List[str]:
        """Gera múltiplas abordagens para um problema."""
        # Abordagens genéricas
        return [
            f"Abordagem analítica: decompor {problema} em partes menores",
            f"Abordagem criativa: buscar analogias e metáforas",
            f"Abordagem prática: focar em soluções aplicáveis imediatamente"
        ]
    
    def _explorar_direcao(self, direcao: str) -> List[str]:
        """Explora uma direção de pensamento."""
        return [
            f"Desdobramento 1 de: {direcao}",
            f"Desdobramento 2 de: {direcao}"
        ]
    
    def _avaliar_solucao(self, solucao: str, problema: str) -> float:
        """Avalia a qualidade de uma solução."""
        # Critérios simples de avaliação
        score = 0.5
        
        if len(solucao) > 30:
            score += 0.2
        if 'analític' in solucao.lower() or 'prátic' in solucao.lower():
            score += 0.1
        if problema.lower() in solucao.lower():
            score += 0.2
        
        return min(1.0, score)
    
    def obter_historico(self) -> List[Dict]:
        """Retorna histórico de raciocínios."""
        return self.historico_raciocinios
    
    def limpar(self):
        """Limpa o estado atual do motor."""
        self.cot = ChainOfThought()
        self.tot = None


# Instância global
_motor_raciocinio = None

def get_motor_raciocinio() -> MotorRaciocinio:
    """Retorna a instância singleton do motor de raciocínio."""
    global _motor_raciocinio
    if _motor_raciocinio is None:
        _motor_raciocinio = MotorRaciocinio()
    return _motor_raciocinio
