"""
Processamento de Linguagem Natural do L.U.C.K.E.D
==================================================

Implementa:
- Tokenizador próprio com suporte a múltiplos idiomas
- Word Embeddings treinados do zero
- Análise sintática e semântica
- Detecção de intenção e sentimento
- Geração de texto
"""

import numpy as np
import re
import json
import os
from typing import Dict, List, Tuple, Optional, Any
from collections import Counter, defaultdict
from datetime import datetime


class Token:
    """Representa um token individual."""
    
    def __init__(self, texto: str, posicao: int, tipo: str = "palavra"):
        self.texto = texto
        self.posicao = posicao
        self.tipo = tipo  # 'palavra', 'pontuacao', 'numero', 'especial'
        self.lemma = texto
        self.pos_tag = ""
    
    def to_dict(self) -> Dict:
        return {
            'texto': self.texto,
            'posicao': self.posicao,
            'tipo': self.tipo,
            'lemma': self.lemma,
            'pos_tag': self.pos_tag
        }


class Tokenizador:
    """
    Tokenizador Proprietário
    =========================
    Implementa tokenização com suporte a múltiplos idiomas.
    """
    
    def __init__(self):
        # Stopwords em português
        self.stopwords_pt = {
            'de', 'do', 'da', 'dos', 'das', 'em', 'um', 'uma', 'uns', 'umas',
            'o', 'a', 'os', 'as', 'que', 'e', 'ou', 'mas', 'se', 'não', 'sim',
            'com', 'para', 'por', 'sem', 'entre', 'sobre', 'após', 'antes',
            'como', 'quando', 'onde', 'quem', 'qual', 'quanto', 'porque',
            'pois', 'portanto', 'assim', 'então', 'logo', 'já', 'ainda',
            'também', 'só', 'apenas', 'mesmo', 'próprio', 'tal', 'tais',
            'todo', 'toda', 'todos', 'todas', 'outro', 'outra', 'outros',
            'outras', 'muito', 'pouco', 'mais', 'menos', 'bem', 'cada',
            'este', 'esta', 'estes', 'estas', 'esse', 'essa', 'esses',
            'essas', 'aquele', 'aquela', 'aqueles', 'aquelas', 'isto', 'isso',
            'aquilo', 'eu', 'tu', 'ele', 'ela', 'nós', 'vós', 'eles', 'elas',
            'me', 'te', 'se', 'nos', 'vos', 'lhes', 'os', 'as', 'lhe', 'o', 'a'
        }
        
        # Padrões de tokenização
        self.padrao_palavra = r'\b[a-zA-ZÀ-ÿ]+\b'
        self.padrao_numero = r'\b\d+(?:\.\d+)?(?:,\d+)?\b'
        self.padrao_pontuacao = r'[.,!?;:\(\)\[\]{}"\'\-–—…]'
        
        # Dicionário de lematização simplificado
        self.lematizador = {
            'fazendo': 'fazer', 'feito': 'fazer', 'fez': 'fazer',
            'dizendo': 'dizer', 'dito': 'dizer', 'disse': 'dizer',
            'indo': 'ir', 'ido': 'ir', 'foi': 'ir', 'vai': 'ir',
            'sendo': 'ser', 'sido': 'ser', 'é': 'ser', 'era': 'ser',
            'tendo': 'ter', 'tido': 'ter', 'teve': 'ter', 'tem': 'ter',
            'correndo': 'correr', 'correu': 'correr',
            'falando': 'falar', 'falou': 'falar',
            'pensando': 'pensar', 'pensou': 'pensar',
        }
    
    def tokenizar(self, texto: str, remover_stopwords: bool = False,
                 lematizar: bool = False) -> List[Token]:
        """Tokeniza um texto em tokens individuais."""
        tokens = []
        posicao = 0
        
        # Encontra todos os matches
        padrao_geral = f'({self.padrao_palavra}|{self.padrao_numero}|{self.padrao_pontuacao})'
        
        for match in re.finditer(padrao_geral, texto, re.IGNORECASE):
            palavra = match.group(0)
            inicio = match.start()
            
            # Determina tipo
            if re.match(self.padrao_palavra, palavra):
                tipo = 'palavra'
                
                # Verifica stopwords
                if remover_stopwords and palavra.lower() in self.stopwords_pt:
                    continue
                
            elif re.match(self.padrao_numero, palavra):
                tipo = 'numero'
            else:
                tipo = 'pontuacao'
            
            token = Token(palavra, inicio, tipo)
            
            # Lematização
            if lematizar and palavra.lower() in self.lematizador:
                token.lemma = self.lematizador[palavra.lower()]
            
            tokens.append(token)
        
        return tokens
    
    def tokenizar_frases(self, texto: str) -> List[List[Token]]:
        """Divide texto em frases e tokeniza cada uma."""
        # Divide por pontuação final
        frases = re.split(r'[.!?]+', texto)
        frases = [f.strip() for f in frases if f.strip()]
        
        return [self.tokenizar(frase) for frase in frases]
    
    def obter_vocabulario(self, textos: List[str], min_freq: int = 2) -> Dict[str, int]:
        """Obtém vocabulário a partir de textos."""
        contador = Counter()
        
        for texto in textos:
            tokens = self.tokenizar(texto, remover_stopwords=True)
            for token in tokens:
                contador[token.texto.lower()] += 1
        
        # Filtra por frequência mínima
        vocabulario = {
            palavra: freq 
            for palavra, freq in contador.items() 
            if freq >= min_freq
        }
        
        return vocabulario


class WordEmbeddings:
    """
    Word Embeddings Treinados do Zero
    ==================================
    Implementa embeddings baseados em co-ocorrência e contexto.
    """
    
    def __init__(self, dimensao: int = 50):
        self.dimensao = dimensao
        self.vocabulario: Dict[str, int] = {}
        self.id_para_palavra: Dict[int, str] = {}
        self.matriz_embeddings: Optional[np.ndarray] = None
        self.matriz_coocorrencia: Optional[np.ndarray] = None
        self.contexto_tamanho = 5
    
    def construir_vocabulary(self, textos: List[str], min_freq: int = 2):
        """Constrói vocabulário a partir de textos."""
        tokenizador = Tokenizador()
        contador = Counter()
        
        for texto in textos:
            tokens = tokenizador.tokenizar(texto, remover_stopwords=True)
            for token in tokens:
                contador[token.texto.lower()] += 1
        
        # Cria vocabulário
        self.vocabulario = {'<PAD>': 0, '<UNK>': 1}
        idx = 2
        
        for palavra, freq in contador.most_common():
            if freq >= min_freq:
                self.vocabulario[palavra] = idx
                self.id_para_palavra[idx] = palavra
                idx += 1
        
        print(f"Vocabulário construído com {len(self.vocabulario)} palavras")
    
    def construir_matriz_coocorrencia(self, textos: List[str]):
        """Constrói matriz de co-ocorrência."""
        n_vocab = len(self.vocabulario)
        self.matriz_coocorrencia = np.zeros((n_vocab, n_vocab), dtype=np.float32)
        
        tokenizador = Tokenizador()
        
        for texto in textos:
            tokens = tokenizador.tokenizar(texto.lower())
            token_ids = [
                self.vocabulario.get(t.texto, 1) 
                for t in tokens 
                if t.tipo == 'palavra'
            ]
            
            # Conta co-ocorrências na janela de contexto
            for i, id_atual in enumerate(token_ids):
                for j in range(max(0, i - self.contexto_tamanho), 
                              min(len(token_ids), i + self.contexto_tamanho + 1)):
                    if i != j:
                        distancia = abs(i - j)
                        peso = 1.0 / distancia  # Pesa mais palavras próximas
                        id_contexto = token_ids[j]
                        self.matriz_coocorrencia[id_atual, id_contexto] += peso
    
    def treinar(self, textos: List[str], epocas: int = 100, 
                taxa_aprendizado: float = 0.01):
        """Treina embeddings usando decomposição de matriz."""
        print("Construindo vocabulário...")
        self.construir_vocabulary(textos)
        
        print("Construindo matriz de co-ocorrência...")
        self.construir_matriz_coocorrencia(textos)
        
        print("Treinando embeddings...")
        # Inicializa embeddings aleatoriamente
        n_vocab = len(self.vocabulario)
        self.matriz_embeddings = np.random.randn(n_vocab, self.dimensao).astype(np.float32) * 0.1
        
        # Usa SVD para inicialização
        try:
            U, S, Vt = np.linalg.svd(self.matriz_coocorrencia, full_matrices=False)
            self.matriz_embeddings = U[:, :self.dimensao] * np.sqrt(S[:self.dimensao])
        except Exception as e:
            print(f"SVD falhou, usando inicialização aleatória: {e}")
        
        # Refinamento com gradient descent (simplificado)
        for epoca in range(epocas):
            perda = self._treinar_epoca(textos, taxa_aprendizado)
            if epoca % 20 == 0:
                print(f"Época {epoca}/{epocas}, Perda: {perda:.4f}")
    
    def _treinar_epoca(self, textos: List[str], lr: float) -> float:
        """Treina uma época usando skip-gram simplificado."""
        tokenizador = Tokenizador()
        perda_total = 0.0
        n_exemplos = 0
        
        for texto in textos:
            tokens = tokenizador.tokenizar(texto.lower())
            token_ids = [
                self.vocabulario.get(t.texto, 1)
                for t in tokens
                if t.tipo == 'palavra'
            ]
            
            for i, id_centro in enumerate(token_ids):
                # Contexto
                for j in range(max(0, i - self.contexto_tamanho),
                              min(len(token_ids), i + self.contexto_tamanho + 1)):
                    if i != j:
                        id_contexto = token_ids[j]
                        perda, grad = self._calcular_perda_gradiente(
                            id_centro, id_contexto
                        )
                        perda_total += perda
                        n_exemplos += 1
                        
                        # Atualiza embeddings
                        if grad is not None:
                            self.matriz_embeddings[id_centro] -= lr * grad
        
        return perda_total / max(n_exemplos, 1)
    
    def _calcular_perda_gradiente(self, id_centro: int, 
                                   id_contexto: int) -> Tuple[float, Optional[np.ndarray]]:
        """Calcula perda e gradiente para um par centro-contexto."""
        embedding_centro = self.matriz_embeddings[id_centro]
        embedding_contexto = self.matriz_embeddings[id_contexto]
        
        # Similaridade cosine
        norma_centro = np.linalg.norm(embedding_centro)
        norma_contexto = np.linalg.norm(embedding_contexto)
        
        if norma_centro < 1e-8 or norma_contexto < 1e-8:
            return 0.0, None
        
        similaridade = np.dot(embedding_centro, embedding_contexto) / (
            norma_centro * norma_contexto
        )
        
        # Perda: queremos similaridade alta para co-ocorrências
        perda = 1.0 - similaridade
        
        # Gradiente simplificado
        grad = -embedding_contexto / (norma_centro * norma_contexto)
        
        return perda, grad
    
    def obter_embedding(self, palavra: str) -> np.ndarray:
        """Obtém embedding para uma palavra."""
        idx = self.vocabulario.get(palavra.lower(), 1)  # 1 = <UNK>
        return self.matriz_embeddings[idx]
    
    def palavras_similares(self, palavra: str, n: int = 10) -> List[Tuple[str, float]]:
        """Encontra palavras similares."""
        embedding_alvo = self.obter_embedding(palavra)
        norma_alvo = np.linalg.norm(embedding_alvo)
        
        similaridades = []
        
        for idx, embedding in enumerate(self.matriz_embeddings):
            if idx < 2:  # Pula <PAD> e <UNK>
                continue
            
            norma = np.linalg.norm(embedding)
            if norma < 1e-8:
                continue
            
            similaridade = np.dot(embedding_alvo, embedding) / (
                norma_alvo * norma
            )
            
            palavra = self.id_para_palavra.get(idx, '')
            if palavra:
                similaridades.append((palavra, similaridade))
        
        # Ordena por similaridade
        similaridades.sort(key=lambda x: x[1], reverse=True)
        
        return similaridades[:n]
    
    def salvar(self, caminho: str):
        """Salva embeddings em disco."""
        dados = {
            'dimensao': self.dimensao,
            'vocabulario': self.vocabulario,
            'id_para_palavra': self.id_para_palavra,
            'embeddings': self.matriz_embeddings.tolist() if self.matriz_embeddings is not None else None
        }
        
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False)
    
    def carregar(self, caminho: str):
        """Carrega embeddings do disco."""
        with open(caminho, 'r', encoding='utf-8') as f:
            dados = json.load(f)
        
        self.dimensao = dados['dimensao']
        self.vocabulario = dados['vocabulario']
        self.id_para_palavra = {int(k): v for k, v in dados['id_para_palavra'].items()}
        
        if dados['embeddings'] is not None:
            self.matriz_embeddings = np.array(dados['embeddings'], dtype=np.float32)


class AnaliseSintatica:
    """
    Análise Sintática
    ==================
    Implementa POS tagging e parsing de dependências.
    """
    
    def __init__(self):
        # Tags POS simplificadas
        self.tags_pos = {
            'substantivo': ['subst'],
            'verbo': ['verb'],
            'adjetivo': ['adj'],
            'advérbio': ['adv'],
            'preposicao': ['prep'],
            'artigo': ['art'],
            'pronome': ['pron'],
            'conjuncao': ['conj'],
            'numeral': ['num'],
            'interjeicao': ['int']
        }
        
        # Padrões para POS tagging
        self.padroes_pos = [
            (r'^[oa]s?$', 'art'),  # Artigos
            (r'^de|do|da|dos|das|em|no|na|nos|nas$', 'prep'),  # Preposições
            (r'^e|ou|mas|se|porque|portanto$', 'conj'),  # Conjunções
            (r'^[mt]e$|^se|^nos|^vos|^lhes|^os|^as|^lhe$', 'pron'),  # Pronomes
            (r'^mente$', 'adv-sufixo'),  # Sufixo adverbial
            (r'^\d+$', 'num'),  # Números
            (r'(ndo|do|to)$', 'verb-ger'),  # Gerúndio/particípio
            (r'(ar|er|ir)$', 'verb-inf'),  # Infinitivo
        ]
    
    def taggear(self, tokens: List[Token]) -> List[Token]:
        """Aplica POS tagging aos tokens."""
        for token in tokens:
            if token.tipo != 'palavra':
                token.pos_tag = token.tipo
                continue
            
            palavra = token.texto.lower()
            pos_tag = 'subst'  # Default
            
            # Verifica padrões
            for padrao, tag in self.padroes_pos:
                if re.search(padrao, palavra):
                    if tag.startswith('verb'):
                        pos_tag = 'verb'
                    elif tag == 'adv-sufixo':
                        pos_tag = 'adv'
                    else:
                        pos_tag = tag
                    break
            
            # Verifica sufixos comuns
            if pos_tag == 'subst':
                if palavra.endswith(('dade', 'ção', 'mento', 'ncia')):
                    pos_tag = 'subst'
                elif palavra.endswith(('vel', 'oso', 'ico', 'al')):
                    pos_tag = 'adj'
            
            token.pos_tag = pos_tag
        
        return tokens
    
    def analisar_frase(self, tokens: List[Token]) -> Dict:
        """Analisa a estrutura sintática de uma frase."""
        # Encontra sujeito (normalmente antes do verbo principal)
        sujeito = None
        predicado = []
        objeto = None
        
        verbo_principal_idx = -1
        
        for i, token in enumerate(tokens):
            if token.pos_tag == 'verb':
                verbo_principal_idx = i
                break
        
        if verbo_principal_idx > 0:
            # Tudo antes do verbo é potencial sujeito
            sujeito_tokens = tokens[:verbo_principal_idx]
            sujeito = ' '.join([t.texto for t in sujeito_tokens])
            
            # Verbo e depois é predicado
            predicado = tokens[verbo_principal_idx:]
            
            # Tenta encontrar objeto direto
            for i, token in enumerate(predicado[1:], 1):
                if token.pos_tag == 'subst' and i > 0:
                    objeto = token.texto
                    break
        
        return {
            'sujeito': sujeito,
            'predicado': ' '.join([t.texto for t in predicado]),
            'objeto': objeto,
            'estrutura': 'SVO' if sujeito and objeto else 'SV' if sujeito else 'V'
        }


class AnaliseSemantica:
    """
    Análise Semântica
    ==================
    Analisa relações entre conceitos e significado.
    """
    
    def __init__(self, embeddings: WordEmbeddings = None):
        self.embeddings = embeddings
        self.relacoes_conceitos = {}
    
    def extrair_relacoes(self, frase: str, tokens: List[Token]) -> List[Dict]:
        """Extrai relações semânticas de uma frase."""
        relacoes = []
        
        # Padrões simples de relação
        padroes = [
            r'(\w+)\s+é\s+(?:um|uma|o|a)\s+(\w+)',  # X é um Y
            r'(\w+)\s+tem\s+(\w+)',  # X tem Y
            r'(\w+)\s+faz\s+(\w+)',  # X faz Y
            r'(\w+)\s+usa\s+(\w+)',  # X usa Y
        ]
        
        for padrao in padroes:
            matches = re.finditer(padrao, frase, re.IGNORECASE)
            for match in matches:
                relacao = {
                    'entidade1': match.group(1),
                    'entidade2': match.group(2),
                    'tipo': self._inferir_tipo_relacao(padrao),
                    'texto': match.group(0)
                }
                relacoes.append(relacao)
        
        return relacoes
    
    def _inferir_tipo_relacao(self, padrao: str) -> str:
        """Inferê o tipo de relação baseado no padrão."""
        if 'é' in padrao:
            return 'E_HIPERONIMO_DE'
        elif 'tem' in padrao:
            return 'TEM_PARTE'
        elif 'faz' in padrao:
            return 'REALIZA_ACAO'
        elif 'usa' in padrao:
            return 'USA_FERRAMENTA'
        return 'RELACIONADO_A'
    
    def calcular_similaridade_semantica(self, texto1: str, 
                                        texto2: str) -> float:
        """Calcula similaridade semântica entre dois textos."""
        if not self.embeddings:
            return 0.5  # Retorna neutro se não há embeddings
        
        tokenizador = Tokenizador()
        
        tokens1 = tokenizador.tokenizar(texto1)
        tokens2 = tokenizador.tokenizar(texto2)
        
        # Calcula embedding médio para cada texto
        embeddings1 = [
            self.embeddings.obter_embedding(t.texto)
            for t in tokens1
            if t.texto.lower() in self.embeddings.vocabulario
        ]
        
        embeddings2 = [
            self.embeddings.obter_embedding(t.texto)
            for t in tokens2
            if t.texto.lower() in self.embeddings.vocabulario
        ]
        
        if not embeddings1 or not embeddings2:
            return 0.0
        
        vetor1 = np.mean(embeddings1, axis=0)
        vetor2 = np.mean(embeddings2, axis=0)
        
        # Similaridade cosine
        norma1 = np.linalg.norm(vetor1)
        norma2 = np.linalg.norm(vetor2)
        
        if norma1 < 1e-8 or norma2 < 1e-8:
            return 0.0
        
        return np.dot(vetor1, vetor2) / (norma1 * norma2)


class DetectorIntencao:
    """
    Detector de Intenção
    =====================
    Detecta a intenção por trás de uma entrada do usuário.
    """
    
    def __init__(self):
        self.intencoes = {
            'pergunta': ['o que', 'quem', 'quando', 'onde', 'por que', 'como', 'qual', 'quanto', '?'],
            'comando': ['abra', 'feche', 'crie', 'delete', 'execute', 'liste', 'mostre', 'faça'],
            'afirmacao': ['sim', 'claro', 'certo', 'exato', 'correto', 'concordo'],
            'negacao': ['não', 'nao', 'jamais', 'discordo', 'errado', 'incorreto'],
            'saudacao': ['oi', 'olá', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'hey', 'hello'],
            'despedida': ['tchau', 'adeus', 'até logo', 'ate logo', 'bye', 'goodbye'],
            'agradecimento': ['obrigado', 'obrigada', 'valeu', 'agradeço', 'grato'],
            'opiniao': ['acho', 'penso', 'creio', 'sinto', 'gosto', 'odeio', 'prefiro']
        }
    
    def detectar(self, texto: str) -> Dict:
        """Detecta a intenção principal e intenções secundárias."""
        texto_lower = texto.lower()
        
        scores = {}
        
        for intencao, palavras_chave in self.intencoes.items():
            score = 0
            for palavra in palavras_chave:
                if palavra in texto_lower:
                    score += 1
            
            # Normaliza pelo número de palavras-chave
            score = score / len(palavras_chave)
            scores[intencao] = score
        
        # Ordena intenções
        intencoes_ordenadas = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        intencao_principal = intencoes_ordenadas[0] if intencoes_ordenadas else ('desconhecido', 0)
        
        return {
            'intencao_principal': intencao_principal[0],
            'confianca': min(1.0, intencao_principal[1] * 2),
            'todas_intencoes': [
                {'intencao': i, 'score': s}
                for i, s in intencoes_ordenadas if s > 0
            ],
            'eh_pergunta': '?' in texto or texto_lower.startswith(tuple(['o que', 'quem', 'como', 'onde', 'quando', 'por que']))
        }


class AnaliseSentimento:
    """
    Análise de Sentimento
    ======================
    Detecta sentimento, ironia e emoções.
    """
    
    def __init__(self):
        self.palavras_positivas = {
            'bom', 'ótimo', 'excelente', 'maravilhoso', 'fantástico',
            'feliz', 'alegre', 'contente', 'satisfeito', 'amor',
            'gostar', 'adorar', 'incrível', 'perfeito', 'sucesso',
            'melhor', 'positivo', 'bom', 'bem', 'legal', 'show'
        }
        
        self.palavras_negativas = {
            'ruim', 'péssimo', 'horrível', 'terrível', 'medíocre',
            'triste', 'infeliz', 'chateado', 'insatisfeito', 'ódio',
            'odiar', 'detestar', 'fracasso', 'erro', 'pior',
            'negativo', 'mal', 'nada', 'nunca', 'jamais'
        }
        
        self.negadores = {'não', 'nao', 'nem', 'nunca', 'jamais'}
        
        self.intensificadores = {'muito', 'extremamente', 'totalmente', 
                                  'completamente', 'absolutamente', 'bastante'}
    
    def analisar(self, texto: str) -> Dict:
        """Analisa o sentimento de um texto."""
        texto_lower = texto.lower()
        palavras = texto_lower.split()
        
        score_base = 0
        score_negado = 0
        
        for i, palavra in enumerate(palavras):
            # Remove pontuação
            palavra_limpa = re.sub(r'[^\w]', '', palavra)
            
            intensificador = 1.0
            negado = False
            
            # Verifica intensificador anterior
            if i > 0 and palavras[i-1] in self.intensificadores:
                intensificador = 1.5
            
            # Verifica negador anterior
            if i > 0 and palavras[i-1] in self.negadores:
                negado = True
            
            if palavra_limpa in self.palavras_positivas:
                if negado:
                    score_negado -= 1 * intensificador
                else:
                    score_base += 1 * intensificador
            
            elif palavra_limpa in self.palavras_negativas:
                if negado:
                    score_negado += 1 * intensificador
                else:
                    score_base -= 1 * intensificador
        
        score_total = score_base + score_negado
        
        # Classifica
        if score_total > 2:
            sentimento = 'muito_positivo'
        elif score_total > 0:
            sentimento = 'positivo'
        elif score_total < -2:
            sentimento = 'muito_negativo'
        elif score_total < 0:
            sentimento = 'negativo'
        else:
            sentimento = 'neutro'
        
        # Detecta ironia (simplificado)
        ironia = self._detectar_ironia(texto)
        
        return {
            'sentimento': sentimento,
            'score': score_total,
            'polaridade': max(-1, min(1, score_total / 5)),
            'ironia': ironia,
            'subjetividade': self._calcular_subjetividade(texto)
        }
    
    def _detectar_ironia(self, texto: str) -> bool:
        """Detecta possíveis indicações de ironia."""
        indicadores = [
            'claro que não', 'óbvio que não', 'sei claro',
            'como não', '!!!', '...', '/s', '/sarcasm'
        ]
        
        texto_lower = texto.lower()
        return any(ind in texto_lower for ind in indicadores)
    
    def _calcular_subjetividade(self, texto: str) -> float:
        """Calcula nível de subjetividade do texto."""
        palavras_subjetivos = {
            'acho', 'penso', 'creio', 'sinto', 'opinião',
            'parece', 'provavelmente', 'talvez', 'possivelmente'
        }
        
        palavras = texto.lower().split()
        count_subjetivo = sum(1 for p in palavras if p in palavras_subjetivos)
        
        return min(1.0, count_subjetivo / len(palavras)) if palavras else 0.0


class GeradorTexto:
    """
    Gerador de Texto
    =================
    Gera texto com controle de estilo, tom e complexidade.
    """
    
    def __init__(self):
        self.modelos_estilo = {
            'formal': {
                'conectivos': ['portanto', 'contudo', 'ademais', 'outrossim', 'nisso'],
                'evitar': ['né', 'tipo', 'aí', 'tá']
            },
            'informal': {
                'conectivos': ['aí', 'então', 'tipo', 'né', 'tá'],
                'evitar': ['outrossim', 'ademais', 'mormente']
            },
            'tecnico': {
                'conectivos': ['consequentemente', 'visto que', 'uma vez que'],
                'evitar': ['tipo', 'né', 'mais ou menos']
            },
            'criativo': {
                'conectivos': ['e então', 'de repente', 'inesperadamente'],
                'evitar': ['basicamente', 'obviamente']
            }
        }
    
    def gerar_resposta(self, contexto: str, intencao: str, 
                      estilo: str = 'neutro', comprimento: str = 'medio') -> str:
        """Gera uma resposta baseada no contexto e intenção."""
        # Templates baseados na intenção
        templates = {
            'pergunta': self._responder_pergunta,
            'comando': self._confirmar_comando,
            'saudacao': self._responder_saudacao,
            'despedida': self._responder_despedida,
            'agradecimento': self._responder_agradecimento,
        }
        
        gerador = templates.get(intencao, self._resposta_padrao)
        resposta = gerador(contexto)
        
        # Ajusta estilo
        resposta = self._ajustar_estilo(resposta, estilo)
        
        # Ajusta comprimento
        resposta = self._ajustar_comprimento(resposta, comprimento)
        
        return resposta
    
    def _responder_pergunta(self, contexto: str) -> str:
        """Gera resposta para uma pergunta."""
        respostas = [
            f"Com base na minha análise, {contexto}",
            f"Aqui está o que encontrei sobre isso: {contexto}",
            f"Deixe-me explicar: {contexto}"
        ]
        return np.random.choice(respostas)
    
    def _confirmar_comando(self, contexto: str) -> str:
        """Confirma execução de comando."""
        return f"Entendido. Vou processar: {contexto}"
    
    def _responder_saudacao(self, contexto: str) -> str:
        """Responde a saudação."""
        saudacoes = [
            "Olá! Como posso ajudar você hoje?",
            "Oi! Estou aqui para auxiliar.",
            "Olá! Em que posso ser útil?"
        ]
        return np.random.choice(saudacoes)
    
    def _responder_despedida(self, contexto: str) -> str:
        """Responde a despedida."""
        despedidas = [
            "Até logo! Volte sempre que precisar.",
            "Tchau! Foi um prazer ajudar.",
            "Até a próxima!"
        ]
        return np.random.choice(despedidas)
    
    def _responder_agradecimento(self, contexto: str) -> str:
        """Responde a agradecimento."""
        respostas = [
            "De nada! Estou aqui para ajudar.",
            "Por nada! Sempre que precisar.",
            "Imagina! É meu prazer."
        ]
        return np.random.choice(respostas)
    
    def _resposta_padrao(self, contexto: str) -> str:
        """Resposta padrão quando intenção não é reconhecida."""
        return f"Interessante. Me conte mais sobre: {contexto}"
    
    def _ajustar_estilo(self, texto: str, estilo: str) -> str:
        """Ajusta o estilo do texto."""
        if estilo not in self.modelos_estilo:
            return texto
        
        modelo = self.modelos_estilo[estilo]
        
        # Adiciona conectivos do estilo
        if np.random.random() < 0.3:
            conectivo = np.random.choice(modelo['conectivos'])
            texto = f"{conectivo.capitalize()}, {texto.lower()}"
        
        return texto
    
    def _ajustar_comprimento(self, texto: str, comprimento: str) -> str:
        """Ajusta o comprimento da resposta."""
        if comprimento == 'curto':
            # Trunca para ~50 palavras
            palavras = texto.split()[:50]
            return ' '.join(palavras)
        elif comprimento == 'longo':
            # Expande com explicações adicionais
            expansoes = [
                "\n\nEm outras palavras, ",
                "\n\nPara contextualizar melhor, ",
                "\n\nVale mencionar também que "
            ]
            if np.random.random() < 0.5:
                texto += np.random.choice(expansoes) + "isso pode variar dependendo do contexto específico."
            return texto
        
        return texto  # medio = sem alteração


# Classes unificadas
class SistemaNLP:
    """
    Sistema de NLP Unificado do L.U.C.K.E.D
    ========================================
    Integra todos os componentes de processamento de linguagem.
    """
    
    def __init__(self, caminho_embeddings: str = None):
        self.tokenizador = Tokenizador()
        self.embeddings = WordEmbeddings(dimensao=50)
        self.analise_sintatica = AnaliseSintatica()
        self.analise_semantica = AnaliseSemantica(self.embeddings)
        self.detector_intencao = DetectorIntencao()
        self.analise_sentimento = AnaliseSentimento()
        self.gerador = GeradorTexto()
        
        # Carrega embeddings se disponível
        if caminho_embeddings and os.path.exists(caminho_embeddings):
            self.embeddings.carregar(caminho_embeddings)
    
    def processar(self, texto: str) -> Dict:
        """Processa completamente um texto."""
        # Tokenização
        tokens = self.tokenizador.tokenizar(texto)
        
        # POS Tagging
        tokens = self.analise_sintatica.taggear(tokens)
        
        # Análise sintática
        estrutura = self.analise_sintatica.analisar_frase(tokens)
        
        # Detecção de intenção
        intencao = self.detector_intencao.detectar(texto)
        
        # Análise de sentimento
        sentimento = self.analise_sentimento.analisar(texto)
        
        # Extração de relações
        relacoes = self.analise_semantica.extrair_relacoes(texto, tokens)
        
        return {
            'tokens': [t.to_dict() for t in tokens],
            'estrutura': estrutura,
            'intencao': intencao,
            'sentimento': sentimento,
            'relacoes': relacoes,
            'texto_original': texto
        }
    
    def responder(self, entrada: str, contexto: str = "", 
                 estilo: str = 'neutro') -> Dict:
        """Gera uma resposta para uma entrada."""
        # Processa entrada
        processamento = self.processar(entrada)
        
        # Gera resposta
        intencao = processamento['intencao']['intencao_principal']
        resposta = self.gerador.gerar_resposta(
            contexto=entrada,
            intencao=intencao,
            estilo=estilo
        )
        
        return {
            'resposta': resposta,
            'processamento': processamento,
            'intencao_detectada': intencao,
            'confianca': processamento['intencao']['confianca']
        }
    
    def treinar_embeddings(self, textos: List[str], epocas: int = 50):
        """Treina embeddings com corpus de texto."""
        self.embeddings.treinar(textos, epocas=epocas)
    
    def salvar_modelos(self, caminho_base: str):
        """Salva todos os modelos."""
        os.makedirs(caminho_base, exist_ok=True)
        
        # Salva embeddings
        self.embeddings.salvar(os.path.join(caminho_base, 'embeddings.json'))
    
    def carregar_modelos(self, caminho_base: str):
        """Carrega todos os modelos."""
        caminho_embeddings = os.path.join(caminho_base, 'embeddings.json')
        if os.path.exists(caminho_embeddings):
            self.embeddings.carregar(caminho_embeddings)


# Instância global
_sistema_nlp = None

def get_sistema_nlp(caminho_embeddings: str = None) -> SistemaNLP:
    """Retorna a instância singleton do sistema NLP."""
    global _sistema_nlp
    if _sistema_nlp is None:
        _sistema_nlp = SistemaNLP(caminho_embeddings)
    return _sistema_nlp
