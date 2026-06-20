/**
 * L.U.C.K.E.D - Frontend Application
 * Interface de usuário para o sistema de IA
 */

// Configuração da API
const API_BASE_URL = 'http://localhost:8000';

// Estado da aplicação
const state = {
    viewAtual: 'chat',
    mensagens: [],
    estaCarregando: false
};

// Elementos DOM
const elements = {};

// Inicialização
document.addEventListener('DOMContentLoaded', () => {
    initializeElements();
    setupEventListeners();
    carregarEstatisticas();
});

function initializeElements() {
    // Navegação
    elements.navBtns = document.querySelectorAll('.nav-btn');
    
    // Chat
    elements.chatMessages = document.getElementById('chat-messages');
    elements.mensagemInput = document.getElementById('mensagem-input');
    elements.btnEnviar = document.getElementById('btn-enviar');
    elements.fileUpload = document.getElementById('file-upload');
    elements.estiloResposta = document.getElementById('estilo-resposta');
    elements.modoRaciocinio = document.getElementById('modo-raciocinio');
    
    // Memória
    elements.memTrabalho = document.getElementById('mem-trabalho');
    elements.memEpisodica = document.getElementById('mem-episodica');
    elements.memSemantica = document.getElementById('mem-semantica');
    elements.memProcedural = document.getElementById('mem-procedural');
    elements.listaConceitos = document.getElementById('lista-conceitos');
    elements.btnConsolidar = document.getElementById('btn-consolidar');
    elements.btnListarConceitos = document.getElementById('btn-listar-conceitos');
    
    // Aprendizado
    elements.aprendizadoUrl = document.getElementById('aprendizado-url');
    elements.btnAprenderUrl = document.getElementById('btn-aprender-url');
    elements.aprendizadoStatus = document.getElementById('aprendizado-status');
    elements.btnIniciarAprendizado = document.getElementById('btn-iniciar-aprendizado');
    elements.btnPararAprendizado = document.getElementById('btn-parar-aprendizado');
    elements.aprendizadoPaginas = document.getElementById('aprendizado-paginas');
    elements.aprendizadoFeedback = document.getElementById('aprendizado-feedback');
    
    // Estatísticas
    elements.statusGeral = document.getElementById('status-geral');
    elements.tempoRaciocinio = document.getElementById('tempo-raciocinio');
    elements.taxaSucesso = document.getElementById('taxa-sucesso');
    elementos.processosTotal = document.getElementById('processos-total');
    elements.historicoRaciocinio = document.getElementById('historico-raciocinio');
    elements.btnAtualizarStats = document.getElementById('btn-atualizar-stats');
}

function setupEventListeners() {
    // Navegação entre views
    elements.navBtns.forEach(btn => {
        btn.addEventListener('click', () => mudarView(btn.dataset.view));
    });
    
    // Chat
    elements.btnEnviar.addEventListener('click', enviarMensagem);
    elements.mensagemInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            enviarMensagem();
        }
    });
    elements.fileUpload.addEventListener('change', uploadArquivo);
    
    // Memória
    elements.btnConsolidar.addEventListener('click', consolidarMemorias);
    elements.btnListarConceitos.addEventListener('click', listarConceitos);
    
    // Aprendizado
    elements.btnAprenderUrl.addEventListener('click', aprenderDeUrl);
    elements.btnIniciarAprendizado.addEventListener('click', iniciarAprendizado);
    elements.btnPararAprendizado.addEventListener('click', pararAprendizado);
    
    // Estatísticas
    elements.btnAtualizarStats.addEventListener('click', carregarEstatisticas);
}

// Navegação
function mudarView(viewName) {
    // Atualiza botões de navegação
    elements.navBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === viewName);
    });
    
    // Atualiza views
    document.querySelectorAll('.view').forEach(view => {
        view.classList.toggle('active', view.id === `view-${viewName}`);
    });
    
    state.viewAtual = viewName;
    
    // Carrega dados específicos da view
    if (viewName === 'memoria') {
        carregarEstatisticasMemoria();
    } else if (viewName === 'estatisticas') {
        carregarEstatisticas();
    } else if (viewName === 'aprendizado') {
        carregarStatusAprendizado();
    }
}

// Chat
async function enviarMensagem() {
    const mensagem = elements.mensagemInput.value.trim();
    if (!mensagem || state.estaCarregando) return;
    
    // Adiciona mensagem do usuário
    adicionarMensagem(mensagem, 'user');
    elements.mensagemInput.value = '';
    
    // Mostra indicador de digitação
    mostrarTypingIndicator();
    state.estaCarregando = true;
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                mensagem: mensagem,
                estilo: elements.estiloResposta.value,
                modo_raciocinio: elements.modoRaciocinio.value
            })
        });
        
        if (!response.ok) throw new Error('Erro na comunicação com o servidor');
        
        const data = await response.json();
        
        // Remove typing indicator
        removerTypingIndicator();
        
        // Adiciona resposta do bot
        adicionarMensagem(data.resposta, 'bot', data);
        
        // Salva ID da mensagem para feedback
        if (data.metadata) {
            state.mensagens[state.mensagens.length - 1].id = data.metadata.intencao;
        }
        
    } catch (error) {
        console.error('Erro ao enviar mensagem:', error);
        removerTypingIndicator();
        adicionarMensagem(
            'Desculpe, ocorreu um erro ao processar sua mensagem. Por favor, tente novamente.',
            'bot'
        );
    } finally {
        state.estaCarregando = false;
    }
}

function adicionarMensagem(conteudo, tipo, metadata = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${tipo}`;
    
    const timestamp = new Date().toLocaleTimeString('pt-BR', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        <div class="message-content">${formatarTexto(conteudo)}</div>
        <div class="message-meta">
            <span class="timestamp">${timestamp}</span>
            ${tipo === 'bot' && metadata.confianca ? 
                `<span class="confianca">Confiança: ${(metadata.confianca * 100).toFixed(0)}%</span>` : ''}
        </div>
        ${tipo === 'bot' ? `
            <div class="feedback-actions">
                <button class="btn-feedback" onclick="enviarFeedback('${conteudo}', 1)">👍</button>
                <button class="btn-feedback" onclick="enviarFeedback('${conteudo}', -1)">👎</button>
            </div>
        ` : ''}
    `;
    
    elements.chatMessages.appendChild(messageDiv);
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
    
    state.mensagens.push({ conteudo, tipo, metadata, timestamp });
}

function formatarTexto(texto) {
    // Formata texto simples para HTML
    return texto
        .replace(/\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/_(.*?)_/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>');
}

function mostrarTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot typing-indicator-container';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;
    elements.chatMessages.appendChild(typingDiv);
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

function removerTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

async function enviarFeedback(conteudo, valor) {
    try {
        await fetch(`${API_BASE_URL}/feedback`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                mensagem_id: conteudo.substring(0, 20),
                feedback: valor
            })
        });
    } catch (error) {
        console.error('Erro ao enviar feedback:', error);
    }
}

async function uploadArquivo(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch(`${API_BASE_URL}/upload/arquivo`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) throw new Error('Erro no upload');
        
        const data = await response.json();
        adicionarMensagem(
            `Arquivo "${data.nome_arquivo}" processado com sucesso! ${data.palavras} palavras extraídas.`,
            'bot'
        );
    } catch (error) {
        console.error('Erro no upload:', error);
        adicionarMensagem('Erro ao processar arquivo. Por favor, tente novamente.', 'bot');
    }
    
    // Limpa input
    event.target.value = '';
}

// Memória
async function carregarEstatisticasMemoria() {
    try {
        const response = await fetch(`${API_BASE_URL}/memoria/estatisticas`);
        const data = await response.json();
        
        elements.memTrabalho.textContent = data.memoria_trabalho?.itens || 0;
        elements.memEpisodica.textContent = data.memoria_episodica?.eventos || 0;
        elements.memSemantica.textContent = data.memoria_semantica?.conceitos || 0;
        elements.memProcedural.textContent = data.memoria_procedural?.procedimentos || 0;
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

async function consolidarMemorias() {
    try {
        const response = await fetch(`${API_BASE_URL}/sistema/consolidar`, {
            method: 'POST'
        });
        
        if (!response.ok) throw new Error('Erro na consolidação');
        
        alert('Memórias consolidadas com sucesso!');
        carregarEstatisticasMemoria();
    } catch (error) {
        console.error('Erro ao consolidar:', error);
        alert('Erro ao consolidar memórias');
    }
}

async function listarConceitos() {
    try {
        const response = await fetch(`${API_BASE_URL}/memoria/conceitos`);
        const data = await response.json();
        
        elements.listaConceitos.innerHTML = data.conceitos
            .map(conceito => `<div class="conceito-item">${conceito}</div>`)
            .join('') || '<p>Nenhum conceito armazenado.</p>';
    } catch (error) {
        console.error('Erro ao listar conceitos:', error);
    }
}

// Aprendizado
async function aprenderDeUrl() {
    const url = elements.aprendizadoUrl.value.trim();
    if (!url) {
        mostrarStatusAprendizado('Por favor, insira uma URL válida.', 'error');
        return;
    }
    
    elements.btnAprenderUrl.disabled = true;
    elements.btnAprenderUrl.innerHTML = '<span class="loading"></span> Processando...';
    
    try {
        const formData = new FormData();
        formData.append('url', url);
        formData.append('categoria', 'web');
        
        const response = await fetch(`${API_BASE_URL}/aprendizado/url`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) throw new Error('Erro ao aprender da URL');
        
        const data = await response.json();
        
        mostrarStatusAprendizado(
            `Conhecimento extraído com sucesso! ${data.fatos_encontrados} fatos encontrados, ${data.fatos_validados} validados.`,
            'success'
        );
        
        elements.aprendizadoUrl.value = '';
    } catch (error) {
        console.error('Erro ao aprender:', error);
        mostrarStatusAprendizado('Erro ao extrair conhecimento da URL.', 'error');
    } finally {
        elements.btnAprenderUrl.disabled = false;
        elements.btnAprenderUrl.textContent = 'Aprender';
    }
}

function mostrarStatusAprendizado(mensagem, tipo) {
    elements.aprendizadoStatus.textContent = mensagem;
    elements.aprendizadoStatus.className = `status-message ${tipo}`;
}

async function iniciarAprendizado() {
    try {
        const formData = new FormData();
        formData.append('urls', 'https://example.com');
        
        const response = await fetch(`${API_BASE_URL}/aprendizado/iniciar`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) throw new Error('Erro ao iniciar aprendizado');
        
        alert('Aprendizado contínuo iniciado!');
    } catch (error) {
        console.error('Erro ao iniciar aprendizado:', error);
        alert('Erro ao iniciar aprendizado contínuo');
    }
}

async function pararAprendizado() {
    try {
        const response = await fetch(`${API_BASE_URL}/aprendizado/parar`, {
            method: 'POST'
        });
        
        if (!response.ok) throw new Error('Erro ao parar aprendizado');
        
        alert('Aprendizado contínuo parado!');
    } catch (error) {
        console.error('Erro ao parar aprendizado:', error);
        alert('Erro ao parar aprendizado');
    }
}

async function carregarStatusAprendizado() {
    try {
        const response = await fetch(`${API_BASE_URL}/aprendizado/status`);
        const data = await response.json();
        
        elements.aprendizadoPaginas.textContent = data.crawler?.paginas_visitadas || 0;
        elements.aprendizadoFeedback.textContent = data.feedback_registrados || 0;
    } catch (error) {
        console.error('Erro ao carregar status:', error);
    }
}

// Estatísticas Gerais
async function carregarEstatisticas() {
    try {
        const response = await fetch(`${API_BASE_URL}/sistema/status`);
        const data = await response.json();
        
        elements.statusGeral.innerHTML = `
            <p>Status: <strong style="color: var(--cor-sucesso)">${data.status}</strong></p>
            <p>Versão: ${data.versao}</p>
        `;
        
        // Meta-cognição
        if (data.raciocinio?.metricas) {
            elements.tempoRaciocinio.textContent = 
                `${data.raciocinio.metricas.tempo_medio_raciocinio.toFixed(2)}s`;
            elements.taxaSucesso.textContent = 
                `${(data.raciocinio.metricas.taxa_sucesso * 100).toFixed(1)}%`;
            elements.processosTotal.textContent = data.raciocinio.total_processos || 0;
        }
        
        // Histórico de raciocínio
        carregarHistoricoRaciocinio();
        
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
        elements.statusGeral.innerHTML = '<p style="color: var(--cor-perigo)">Erro ao carregar status</p>';
    }
}

async function carregarHistoricoRaciocinio() {
    try {
        const response = await fetch(`${API_BASE_URL}/raciocinio/historico`);
        const data = await response.json();
        
        elements.historicoRaciocinio.innerHTML = data.historico
            .map(item => `
                <div class="conceito-item">
                    <strong>${item.modo}</strong>: ${item.problema.substring(0, 100)}...
                    <br><small>${new Date(item.timestamp).toLocaleString('pt-BR')}</small>
                </div>
            `)
            .join('') || '<p>Nenhum raciocínio registrado.</p>';
    } catch (error) {
        console.error('Erro ao carregar histórico:', error);
    }
}

// Utilitários
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Exporta funções para uso global
window.enviarFeedback = enviarFeedback;
