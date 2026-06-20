"""
API Server do L.U.C.K.E.D
==========================

Implementa a API REST usando FastAPI com:
- Endpoints para chat
- Gerenciamento de memória
- Controle de aprendizado
- Upload de arquivos
- Estatísticas do sistema
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import os
import json

# Importa componentes do L.U.C.K.E.D
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.memory import get_sistema_memoria, SistemaMemoria
from src.core.reasoning import get_motor_raciocinio, MotorRaciocinio
from src.core.learning import get_sistema_aprendizado, SistemaAprendizado
from src.nlp import get_sistema_nlp, SistemaNLP


class ChatRequest(BaseModel):
    """Modelo para requisição de chat."""
    mensagem: str
    contexto: Optional[str] = ""
    estilo: Optional[str] = "neutro"
    modo_raciocinio: Optional[str] = "cot"


class ChatResponse(BaseModel):
    """Modelo para resposta de chat."""
    resposta: str
    intencao: str
    sentimento: str
    confianca: float
    raciocinio: Optional[Dict] = None
    metadata: Dict = {}


class FeedbackRequest(BaseModel):
    """Modelo para feedback."""
    mensagem_id: str
    feedback: float  # -1.0 a 1.0


# Inicializa FastAPI
app = FastAPI(
    title="L.U.C.K.E.D API",
    description="Inteligência Artificial Autônoma e Proprietária",
    version="1.0.0"
)

# Configura CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instâncias dos sistemas (lazy loading)
_memoria: Optional[SistemaMemoria] = None
_raciocinio: Optional[MotorRaciocinio] = None
_aprendizado: Optional[SistemaAprendizado] = None
_nlp: Optional[SistemaNLP] = None


def get_memoria() -> SistemaMemoria:
    global _memoria
    if _memoria is None:
        _memoria = get_sistema_memoria("Memoria")
    return _memoria


def get_raciocinio() -> MotorRaciocinio:
    global _raciocinio
    if _raciocinio is None:
        _raciocinio = get_motor_raciocinio()
    return _raciocinio


def get_aprendizado() -> SistemaAprendizado:
    global _aprendizado
    if _aprendizado is None:
        _aprendizado = get_sistema_aprendizado("Memoria")
    return _aprendizado


def get_nlp() -> SistemaNLP:
    global _nlp
    if _nlp is None:
        _nlp = get_sistema_nlp()
    return _nlp


@app.get("/")
async def root():
    """Endpoint raiz com informações da API."""
    return {
        "nome": "L.U.C.K.E.D",
        "versao": "1.0.0",
        "descricao": "Inteligência Artificial Autônoma e Proprietária",
        "status": "online"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Processa uma mensagem de chat e retorna uma resposta.
    
    - **mensagem**: Texto da mensagem do usuário
    - **contexto**: Contexto adicional (opcional)
    - **estilo**: Estilo da resposta (neutro, formal, informal, tecnico, criativo)
    - **modo_raciocinio**: Modo de raciocínio (cot, tot, reflexivo)
    """
    nlp = get_nlp()
    memoria = get_memoria()
    raciocinio = get_raciocinio()
    
    # Processa entrada com NLP
    processamento = nlp.processar(request.mensagem)
    
    # Busca conhecimento relevante na memória
    conhecimento = memoria.buscar_conhecimento(request.mensagem)
    
    # Executa raciocínio se necessário
    resultado_raciocinio = None
    if processamento['intencao']['eh_pergunta'] or request.modo_raciocinio != 'none':
        resultado_raciocinio = raciocinio.raciocinar(
            request.mensagem,
            modo=request.modo_raciocinio
        )
    
    # Gera resposta
    resposta_data = nlp.responder(
        entrada=request.mensagem,
        contexto=request.contexto or "",
        estilo=request.estilo
    )
    
    resposta = resposta_data['resposta']
    
    # Adiciona contexto da memória se disponível
    if conhecimento['semantica']:
        conceitos = [c['nome'] for c in conhecimento['semantica'][:3]]
        resposta += f"\n\n[Conceitos relacionados: {', '.join(conceitos)}]"
    
    # Armazena interação na memória
    metadata = {
        'intencao': processamento['intencao']['intencao_principal'],
        'sentimento': processamento['sentimento']['sentimento'],
        'confianca': processamento['intencao']['confianca']
    }
    
    memoria.adicionar_interacao(
        entrada=request.mensagem,
        resposta=resposta,
        metadata=metadata
    )
    
    return ChatResponse(
        resposta=resposta,
        intencao=processamento['intencao']['intencao_principal'],
        sentimento=processamento['sentimento']['sentimento'],
        confianca=processamento['intencao']['confianca'],
        raciocinio=resultado_raciocinio,
        metadata=metadata
    )


@app.post("/feedback")
async def receber_feedback(request: FeedbackRequest):
    """
    Recebe feedback sobre uma resposta.
    
    - **mensagem_id**: ID da mensagem
    - **feedback**: Valor entre -1.0 (negativo) e 1.0 (positivo)
    """
    aprendizado = get_aprendizado()
    
    # Registra feedback para aprendizado por reforço
    aprendizado.reforco.registrar_feedback(
        acao=f"resposta_{request.mensagem_id}",
        recompensa=request.feedback,
        estado=""
    )
    
    return {"status": "feedback registrado", "valor": request.feedback}


@app.get("/memoria/estatisticas")
async def obter_estatisticas_memoria():
    """Retorna estatísticas sobre o uso da memória."""
    memoria = get_memoria()
    return memoria.obter_estatisticas()


@app.get("/memoria/conceitos")
async def listar_conceitos():
    """Lista todos os conceitos na memória semântica."""
    memoria = get_memoria()
    return {
        'conceitos': list(memoria.semantica.conceitos.keys()),
        'total': len(memoria.semantica.conceitos)
    }


@app.get("/memoria/conceito/{nome}")
async def obter_conceito(nome: str):
    """Obtém detalhes de um conceito específico."""
    memoria = get_memoria()
    conceito = memoria.semantica.buscar_conceito(nome)
    
    if not conceito:
        raise HTTPException(status_code=404, detail="Conceito não encontrado")
    
    return conceito


@app.post("/aprendizado/url")
async def aprender_de_url(url: str = Form(...), categoria: str = Form("web")):
    """
    Aprende conhecimento de uma URL específica.
    
    - **url**: URL da página para extrair conhecimento
    - **categoria**: Categoria do conhecimento
    """
    aprendizado = get_aprendizado()
    
    resultado = aprendizado.aprender_de_url(url, categoria)
    
    if not resultado:
        raise HTTPException(status_code=400, detail="Falha ao processar URL")
    
    return resultado


@app.get("/aprendizado/status")
async def status_aprendizado():
    """Retorna status do sistema de aprendizado."""
    aprendizado = get_aprendizado()
    return aprendizado.obter_estatisticas()


@app.post("/aprendizado/iniciar")
async def iniciar_aprendizado_continuo(urls: List[str] = Form(...)):
    """Inicia aprendizado contínuo em background."""
    aprendizado = get_aprendizado()
    
    aprendizado.iniciar_aprendizado_continuo(urls, intervalo=3600)
    
    return {"status": "aprendizado iniciado", "urls": urls}


@app.post("/aprendizado/parar")
async def parar_aprendizado():
    """Para o aprendizado contínuo."""
    aprendizado = get_aprendizado()
    aprendizado.parar_aprendizado()
    
    return {"status": "aprendizado parado"}


@app.post("/upload/arquivo")
async def upload_arquivo(file: UploadFile = File(...)):
    """
    Faz upload de um arquivo para processamento.
    
    Suporta: .txt, .json, .md
    """
    conteudo = await file.read()
    
    try:
        texto = conteudo.decode('utf-8')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao ler arquivo: {str(e)}")
    
    # Extrai conhecimento do arquivo
    memoria = get_memoria()
    memoria.extrair_conhecimento(texto, categoria="arquivo")
    
    return {
        "status": "sucesso",
        "nome_arquivo": file.filename,
        "tamanho": len(texto),
        "palavras": len(texto.split())
    }


@app.get("/raciocinio/historico")
async def historico_raciocinio():
    """Retorna histórico de raciocínios realizados."""
    raciocinio = get_raciocinio()
    return {
        'historico': raciocinio.obter_historico()[-20:],  # Últimos 20
        'total': len(raciocinio.obter_historico())
    }


@app.get("/raciocinio/meta-cognicao")
async def relatorio_meta_cognicao():
    """Retorna relatório de meta-cognição."""
    raciocinio = get_raciocinio()
    return raciocinio.meta_cognicao.obter_relatorio()


@app.get("/sistema/status")
async def status_sistema():
    """Retorna status completo do sistema L.U.C.K.E.D."""
    memoria = get_memoria()
    raciocinio = get_raciocinio()
    aprendizado = get_aprendizado()
    
    return {
        "nome": "L.U.C.K.E.D",
        "versao": "1.0.0",
        "status": "operacional",
        "componentes": {
            "memoria": memoria.obter_estatisticas(),
            "raciocinio": raciocinio.meta_cognicao.obter_relatorio(),
            "aprendizado": aprendizado.obter_estatisticas()
        }
    }


@app.post("/sistema/consolidar")
async def consolidar_memorias():
    """Consolida memórias antigas para otimizar espaço."""
    memoria = get_memoria()
    memoria.consolidar_memorias()
    
    return {"status": "memórias consolidadas"}


@app.get("/nlp/processar")
async def processarTexto(texto: str):
    """Processa um texto com NLP completo."""
    nlp = get_nlp()
    return nlp.processar(texto)


# Serve arquivos estáticos do frontend
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
