"""
Sistema de Aprendizado Autônomo do L.U.C.K.E.D
===============================================

Implementa:
- Crawler Web inteligente
- Extrator de conhecimento
- Sistema de validação
- Consolidação de conhecimento
- Detecção de contradições
- Aprendizado por reforço
"""

import json
import os
import hashlib
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Set
from urllib.parse import urljoin, urlparse
import re

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

from .memory import get_sistema_memoria


class PaginaWeb:
    """Representa uma página web processada."""
    
    def __init__(self, url: str, conteudo: str, metadata: Dict = None):
        self.url = url
        self.conteudo = conteudo
        self.metadata = metadata or {}
        self.timestamp = datetime.now()
        self.links_encontrados = []
        self.conhecimento_extraido = []
    
    def to_dict(self) -> Dict:
        return {
            'url': self.url,
            'conteudo': self.conteudo[:500],  # Preview
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat(),
            'links_count': len(self.links_encontrados),
            'conhecimento_count': len(self.conhecimento_extraido)
        }


class CrawlerWeb:
    """
    Crawler Web Inteligente
    ========================
    Navega pela internet extraindo conhecimento de forma autônoma.
    """
    
    def __init__(self, max_paginas: int = 100, delay: float = 1.0):
        self.max_paginas = max_paginas
        self.delay = delay
        self.paginas_visitadas: Set[str] = set()
        self.fila_urls: List[str] = []
        self.paginas_processadas: List[PaginaWeb] = []
        self.dominios_permitidos = []  # Empty = todos permitidos
        self.em_execucao = False
        self.thread: Optional[threading.Thread] = None
    
    def adicionar_semente(self, url: str):
        """Adiciona uma URL semente para o crawler."""
        if url not in self.fila_urls:
            self.fila_urls.append(url)
    
    def _deve_visitar(self, url: str) -> bool:
        """Verifica se a URL deve ser visitada."""
        if url in self.paginas_visitadas:
            return False
        
        if len(self.paginas_visitadas) >= self.max_paginas:
            return False
        
        parsed = urlparse(url)
        
        # Verifica domínio permitido
        if self.dominios_permitidos:
            if not any(d in parsed.netloc for d in self.dominios_permitidos):
                return False
        
        # Evita certos tipos de URLs
        extensoes_bloqueadas = ['.pdf', '.jpg', '.png', '.gif', '.zip']
        if any(url.lower().endswith(ext) for ext in extensoes_bloqueadas):
            return False
        
        return True
    
    def _obter_pagina(self, url: str) -> Optional[str]:
        """Obtém o conteúdo HTML de uma URL."""
        if not HAS_REQUESTS:
            return None
        
        try:
            headers = {
                'User-Agent': 'L.U.C.K.E.D-Crawler/1.0'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Erro ao obter {url}: {e}")
            return None
    
    def _extrair_links(self, html: str, base_url: str) -> List[str]:
        """Extrai todos os links de uma página HTML."""
        if not HAS_REQUESTS:
            return []
        
        links = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            for tag in soup.find_all('a', href=True):
                href = tag['href']
                # Converte para URL absoluta
                url_absoluta = urljoin(base_url, href)
                
                # Verifica se é URL válida
                if url_absoluta.startswith('http'):
                    links.append(url_absoluta)
        except Exception as e:
            print(f"Erro ao extrair links: {e}")
        
        return links
    
    def _extrair_conteudo(self, html: str) -> str:
        """Extrai o conteúdo textual principal de uma página."""
        if not HAS_REQUESTS:
            return ""
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove elementos não essenciais
            for elemento in soup(['script', 'style', 'nav', 'footer', 'header']):
                elemento.decompose()
            
            # Extrai texto
            texto = soup.get_text(separator=' ', strip=True)
            
            # Limpa espaços extras
            texto = re.sub(r'\s+', ' ', texto)
            
            return texto[:10000]  # Limita tamanho
        except Exception as e:
            print(f"Erro ao extrair conteúdo: {e}")
            return ""
    
    def processar_pagina(self, url: str) -> Optional[PaginaWeb]:
        """Processa uma única página."""
        if not self._deve_visitar(url):
            return None
        
        html = self._obter_pagina(url)
        if not html:
            return None
        
        conteudo = self._extrair_conteudo(html)
        links = self._extrair_links(html, url)
        
        pagina = PaginaWeb(
            url=url,
            conteudo=conteudo,
            metadata={
                'titulo': self._extrair_titulo(html),
                'descricao': self._extrair_descricao(html),
                'palavras_count': len(conteudo.split())
            }
        )
        pagina.links_encontrados = links
        
        self.paginas_visitadas.add(url)
        self.paginas_processadas.append(pagina)
        
        # Adiciona novos links à fila
        for link in links:
            if link not in self.fila_urls and link not in self.paginas_visitadas:
                self.fila_urls.append(link)
        
        return pagina
    
    def _extrair_titulo(self, html: str) -> str:
        """Extrai o título da página."""
        if not HAS_REQUESTS:
            return ""
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            title = soup.find('title')
            return title.string if title else ""
        except:
            return ""
    
    def _extrair_descricao(self, html: str) -> str:
        """Extrai a meta descrição da página."""
        if not HAS_REQUESTS:
            return ""
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            meta = soup.find('meta', attrs={'name': 'description'})
            return meta.get('content', '') if meta else ""
        except:
            return ""
    
    def executar(self, callback=None):
        """Executa o crawler em modo síncrono."""
        self.em_execucao = True
        paginas_processadas = 0
        
        while self.fila_urls and paginas_processadas < self.max_paginas:
            if not self.em_execucao:
                break
            
            url = self.fila_urls.pop(0)
            pagina = self.processar_pagina(url)
            
            if pagina:
                paginas_processadas += 1
                if callback:
                    callback(pagina)
            
            time.sleep(self.delay)
        
        self.em_execucao = False
        return self.paginas_processadas
    
    def executar_async(self, callback=None):
        """Executa o crawler em thread separada."""
        self.thread = threading.Thread(target=self.executar, args=(callback,))
        self.thread.daemon = True
        self.thread.start()
    
    def parar(self):
        """Para a execução do crawler."""
        self.em_execucao = False
        if self.thread:
            self.thread.join(timeout=5)
    
    def obter_estatisticas(self) -> Dict:
        """Retorna estatísticas do crawler."""
        return {
            'paginas_visitadas': len(self.paginas_visitadas),
            'urls_na_fila': len(self.fila_urls),
            'max_paginas': self.max_paginas,
            'em_execucao': self.em_execucao
        }


class ExtratorConhecimento:
    """
    Extrator de Conhecimento
    =========================
    Identifica informações relevantes em textos não estruturados.
    """
    
    def __init__(self):
        self.padroes_fatos = [
            r'([A-Z][a-z]+) é (?:um|uma|o|a) ([\w\s]+)',  # "X é um Y"
            r'([A-Z][\w\s]+) foi (?:criado|fundado|inventado) em (\d{4})',
            r'([A-Z][\w\s]+) (?:nasceu|morceu) em ([\w\s]+)',
            r'([A-Z][\w\s]+) (?:desenvolveu|criou|inventou) ([\w\s]+)',
        ]
        
        self.categorias = {
            'pessoa': ['nascimento', 'morte', 'profissão', 'nacionalidade'],
            'lugar': ['localização', 'população', 'área', 'clima'],
            'evento': ['data', 'local', 'participantes', 'resultado'],
            'conceito': ['definição', 'origem', 'aplicações', 'exemplos']
        }
    
    def extrair_fatos(self, texto: str) -> List[Dict]:
        """Extrai fatos estruturados de um texto."""
        fatos = []
        
        for padrao in self.padroes_fatos:
            matches = re.finditer(padrao, texto)
            for match in matches:
                fato = {
                    'texto_original': match.group(0),
                    'entidades': list(match.groups()),
                    'tipo': self._classificar_fato(match.group(0)),
                    'confianca': 0.8
                }
                fatos.append(fato)
        
        return fatos
    
    def _classificar_fato(self, texto: str) -> str:
        """Classifica o tipo de fato."""
        texto_lower = texto.lower()
        
        if any(p in texto_lower for p in ['nasceu', 'morceu', 'pessoa']):
            return 'pessoa'
        elif any(l in texto_lower for l in ['cidade', 'país', 'local']):
            return 'lugar'
        elif any(e in texto_lower for e in ['evento', 'acontecimento']):
            return 'evento'
        else:
            return 'conceito'
    
    def extrair_entidades_nomeadas(self, texto: str) -> List[Dict]:
        """Extrai entidades nomeadas (NER simplificado)."""
        entidades = []
        
        # Padrão para nomes próprios (palavras capitalizadas sequenciais)
        padrao_nomes = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        
        for match in re.finditer(padrao_nomes, texto):
            entidade = {
                'texto': match.group(1),
                'tipo': self._inferir_tipo_entidade(match.group(1)),
                'posicao': match.span()
            }
            entidades.append(entidade)
        
        return entidades
    
    def _inferir_tipo_entidade(self, texto: str) -> str:
        """Inferê o tipo de entidade baseado em padrões."""
        # Implementação simplificada
        if len(texto.split()) > 2:
            return 'ORGANIZACAO'
        elif texto.endswith(('ia', 'ade', 'ção')):
            return 'CONCEITO'
        else:
            return 'PESSOA'
    
    def extrair_relacoes(self, entidades: List[Dict], texto: str) -> List[Dict]:
        """Extrai relações entre entidades."""
        relacoes = []
        
        for i, ent1 in enumerate(entidades):
            for ent2 in entidades[i+1:]:
                # Verifica proximidade no texto
                dist = abs(ent1['posicao'][0] - ent2['posicao'][0])
                if dist < 100:  # Entidades próximas
                    relacao = {
                        'entidade1': ent1['texto'],
                        'entidade2': ent2['texto'],
                        'tipo': 'RELACIONADO_A',
                        'proximidade': dist
                    }
                    relacoes.append(relacao)
        
        return relacoes


class ValidadorConhecimento:
    """
    Sistema de Validação de Conhecimento
    =====================================
    Verifica a veracidade das informações extraídas.
    """
    
    def __init__(self):
        self.fontes_confiaveis = set()
        self.fatos_verificados = {}
        self.contradicoes = []
    
    def adicionar_fonte_confiavel(self, dominio: str):
        """Adiciona um domínio à lista de fontes confiáveis."""
        self.fontes_confiaveis.add(dominio)
    
    def verificar_fato(self, fato: Dict, fonte: str = None) -> Dict:
        """Verifica a confiabilidade de um fato."""
        resultado = {
            'fato': fato,
            'verificado': False,
            'confianca': 0.5,
            'razao': ''
        }
        
        # Verifica se já foi verificado antes
        hash_fato = hashlib.md5(str(fato).encode()).hexdigest()
        if hash_fato in self.fatos_verificados:
            resultado['verificado'] = True
            resultado['confianca'] = self.fatos_verificados[hash_fato]
            return resultado
        
        # Verifica fonte
        if fonte:
            parsed = urlparse(fonte)
            if parsed.netloc in self.fontes_confiaveis:
                resultado['confianca'] = 0.9
                resultado['razao'] = 'Fonte confiável'
        
        # Verifica consistência interna
        if self._verificar_consistencia(fato):
            resultado['confianca'] += 0.1
        
        # Verifica contradições
        contradicoes = self._verificar_contradicoes(fato)
        if contradicoes:
            resultado['confianca'] -= 0.3
            resultado['razao'] = 'Possível contradição detectada'
            self.contradicoes.extend(contradicoes)
        
        resultado['confianca'] = max(0.0, min(1.0, resultado['confianca'])
)
        resultado['verificado'] = resultado['confianca'] > 0.7
        
        # Armazena resultado
        self.fatos_verificados[hash_fato] = resultado['confianca']
        
        return resultado
    
    def _verificar_consistencia(self, fato: Dict) -> bool:
        """Verifica consistência interna do fato."""
        # Implementação básica
        return True
    
    def _verificar_contradicoes(self, fato: Dict) -> List[Dict]:
        """Verifica se há contradições com fatos conhecidos."""
        contradicoes = []
        
        # Verifica em fatos verificados
        for hash_fato, confianca in self.fatos_verificados.items():
            # Comparação simplificada
            pass
        
        return contradicoes


class ConsolidadorConhecimento:
    """
    Consolidador de Conhecimento
    =============================
    Integra novas informações ao conhecimento existente.
    """
    
    def __init__(self):
        self.memoria = get_sistema_memoria()
    
    def consolidar(self, fatos: List[Dict], categoria: str = "geral"):
        """Consolida fatos na memória semântica."""
        for fato in fatos:
            if fato.get('confianca', 0) > 0.7:
                # Extrai conceito principal
                entidades = fato.get('entidades', [])
                if entidades:
                    conceito_principal = entidades[0] if isinstance(entidades[0], str) else str(entidades[0])
                    
                    definicao = fato.get('texto_original', str(fato))
                    
                    self.memoria.semantica.adicionar_conceito(
                        nome=conceito_principal,
                        definicao=definicao,
                        categoria=categoria,
                        metadata=fato
                    )
    
    def detectar_conflitos(self) -> List[Dict]:
        """Detecta conflitos no conhecimento armazenado."""
        conflitos = []
        
        conceitos = self.memoria.semantica.conceitos
        
        for nome1, conceito1 in conceitos.items():
            for nome2, conceito2 in conceitos.items():
                if nome1 != nome2:
                    # Verifica definições conflitantes
                    if self._sao_similares(nome1, nome2):
                        if not self._definicoes_compativeis(conceito1, conceito2):
                            conflitos.append({
                                'conceito1': nome1,
                                'conceito2': nome2,
                                'tipo': 'CONFLITO_DEFINICAO'
                            })
        
        return conflitos
    
    def _sao_similares(self, nome1: str, nome2: str) -> bool:
        """Verifica se dois nomes são similares."""
        return nome1.lower() in nome2.lower() or nome2.lower() in nome1.lower()
    
    def _definicoes_compativeis(self, c1: Dict, c2: Dict) -> bool:
        """Verifica se duas definições são compatíveis."""
        # Implementação simplificada
        return True
    
    def resolver_conflito(self, conflito: Dict, criterio: str = "mais_recente"):
        """Resolve um conflito usando critérios específicos."""
        if criterio == "mais_recente":
            # Mantém o conceito mais recente
            pass
        elif criterio == "maior_confianca":
            # Mantém o conceito com maior confiança
            pass


class AprendizadoReforco:
    """
    Aprendizado por Reforço
    ========================
    Aprende baseado em feedback implícito e explícito.
    """
    
    def __init__(self):
        self.recompensas = {}
        politicas = {}
        self.historico_acoes = []
    
    def registrar_feedback(self, acao: str, recompensa: float, 
                          estado: str = ""):
        """Registra feedback sobre uma ação."""
        chave = f"{estado}:{acao}"
        
        if chave not in self.recompensas:
            self.recompensas[chave] = []
        
        self.recompensas[chave].append(recompensa)
        self.historico_acoes.append({
            'acao': acao,
            'recompensa': recompensa,
            'estado': estado,
            'timestamp': datetime.now().isoformat()
        })
    
    def obter_valor_acao(self, acao: str, estado: str = "") -> float:
        """Obtém o valor esperado de uma ação."""
        chave = f"{estado}:{acao}"
        
        if chave not in self.recompensas:
            return 0.0
        
        return sum(self.recompensas[chave]) / len(self.recompensas[chave])
    
    def selecionar_acao(self, estado: str, acoes_possiveis: List[str],
                       exploracao: float = 0.1) -> str:
        """Seleciona uma ação usando estratégia epsilon-greedy."""
        if len(acoes_possiveis) == 0:
            return ""
        
        # Exploração
        if np.random.random() < exploracao:
            return np.random.choice(acoes_possiveis)
        
        # Explotação
        valores = {
            acao: self.obter_valor_acao(acao, estado) 
            for acao in acoes_possiveis
        }
        
        return max(valores.keys(), key=lambda k: valores[k])
    
    def obter_politica_otima(self, estados: List[str], 
                            acoes_possiveis: List[str]) -> Dict:
        """Computa a política ótima baseada no histórico."""
        politica = {}
        
        for estado in estados:
            valores = {
                acao: self.obter_valor_acao(acao, estado)
                for acao in acoes_possiveis
            }
            melhor_acao = max(valores.keys(), key=lambda k: valores[k])
            politica[estado] = melhor_acao
        
        return politica


class SistemaAprendizado:
    """
    Sistema de Aprendizado Autônomo Unificado
    ==========================================
    Integra todos os componentes de aprendizado.
    """
    
    def __init__(self, caminho_memoria: str = "Memoria"):
        self.memoria = get_sistema_memoria(caminho_memoria)
        self.crawler = CrawlerWeb()
        self.extrator = ExtratorConhecimento()
        self.validador = ValidadorConhecimento()
        self.consolidador = ConsolidadorConhecimento()
        self.reforco = AprendizadoReforco()
        
        self.aprendizado_ativo = False
        self.thread_aprendizado: Optional[threading.Thread] = None
    
    def aprender_de_url(self, url: str, categoria: str = "web"):
        """Aprende conhecimento de uma URL específica."""
        pagina = self.crawler.processar_pagina(url)
        
        if pagina:
            # Extrai fatos
            fatos = self.extrator.extrair_fatos(pagina.conteudo)
            
            # Valida fatos
            for fato in fatos:
                validacao = self.validador.verificar_fato(fato, url)
                
                if validacao['verificado']:
                    # Consolida na memória
                    self.consolidador.consolidar([fato], categoria)
            
            # Extrai entidades e relações
            entidades = self.extrator.extrair_entidades_nomeadas(pagina.conteudo)
            relacoes = self.extrator.extrair_relacoes(entidades, pagina.conteudo)
            
            return {
                'pagina': pagina.to_dict(),
                'fatos_encontrados': len(fatos),
                'fatos_validados': sum(1 for f in fatos if self.validador.verificar_fato(f, url)['verificado']),
                'entidades': len(entidades),
                'relacoes': len(relacoes)
            }
        
        return None
    
    def iniciar_aprendizado_continuo(self, urls_sementes: List[str],
                                    intervalo: int = 3600):
        """Inicia aprendizado contínuo em background."""
        def loop_aprendizado():
            self.aprendizado_ativo = True
            
            # Adiciona seeds ao crawler
            for url in urls_sementes:
                self.crawler.adicionar_semente(url)
            
            while self.aprendizado_ativo:
                # Processa algumas páginas
                self.crawler.executar()
                
                # Consolida conhecimento
                self.consolidador.consolidar_memorias()
                
                # Detecta conflitos
                conflitos = self.consolidador.detectar_conflitos()
                for conflito in conflitos:
                    self.consolidador.resolver_conflito(conflito)
                
                # Aguarda próximo ciclo
                time.sleep(intervalo)
        
        self.thread_aprendizado = threading.Thread(target=loop_aprendizado)
        self.thread_aprendizado.daemon = True
        self.thread_aprendizado.start()
    
    def parar_aprendizado(self):
        """Para o aprendizado contínuo."""
        self.aprendizado_ativo = False
        self.crawler.parar()
        if self.thread_aprendizado:
            self.thread_aprendizado.join(timeout=5)
    
    def aprender_de_conversa(self, entrada: str, resposta: str, 
                            feedback: float = 1.0):
        """Aprende de uma interação com o usuário."""
        # Extrai conhecimento da conversa
        fatos = self.extrator.extrair_fatos(entrada + " " + resposta)
        
        # Registra feedback
        self.reforco.registrar_feedback(
            acao="resposta_gerada",
            recompensa=feedback,
            estado=entrada[:50]
        )
        
        # Consolida se feedback positivo
        if feedback > 0.5:
            self.consolidador.consolidar(fatos, categoria="conversa")
    
    def obter_estatisticas(self) -> Dict:
        """Retorna estatísticas do sistema de aprendizado."""
        return {
            'crawler': self.crawler.obter_estatisticas(),
            'memoria': self.memoria.obter_estatisticas(),
            'aprendizado_ativo': self.aprendizado_ativo,
            'feedback_registrados': len(self.reforco.historico_acoes)
        }


# Instância global
_sistema_aprendizado = None

def get_sistema_aprendizado(caminho_memoria: str = "Memoria") -> SistemaAprendizado:
    """Retorna a instância singleton do sistema de aprendizado."""
    global _sistema_aprendizado
    if _sistema_aprendizado is None:
        _sistema_aprendizado = SistemaAprendizado(caminho_memoria)
    return _sistema_aprendizado
