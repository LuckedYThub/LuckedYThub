# L.U.C.K.E.D - Inteligência Artificial Autônoma e Proprietária

![L.U.C.K.E.D Logo](https://img.shields.io/badge/L.U.C.K.E.D-IA%20Aut%C3%B4noma-purple)
![Versão](https://img.shields.io/badge/vers%C3%A3o-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)

**L.U.C.K.E.D** (pronunciado "Lucked") é um sistema de Inteligência Artificial **100% proprietário**, construído do ZERO usando matemática pura, álgebra linear, cálculo e algoritmos proprietários.

## 🎯 Características Principais

- ✅ **Sem APIs externas** - Não depende de OpenAI, Google, Anthropic, etc.
- ✅ **Sem modelos pré-treinados** - Nada de GPT, BERT, LLaMA, etc.
- ✅ **Sem frameworks pesados** - Sem TensorFlow, PyTorch, HuggingFace
- ✅ **100% local** - Roda inteiramente na máquina do usuário
- ✅ **Aprendizado contínuo** - Aprende sem supervisão humana

## 🏗️ Arquitetura

```
L.U.C.K.E.D
├── Motor de Raciocínio Cognitivo
│   ├── Chain-of-Thought (CoT)
│   ├── Tree-of-Thought (ToT)
│   ├── Self-Reflection
│   └── Meta-cognição
├── Sistema de Memória Hierárquica
│   ├── Memória de Trabalho
│   ├── Memória Episódica
│   ├── Memória Semântica
│   ├── Memória Procedural
│   └── Memória Emocional
├── Processamento de Linguagem Natural
│   ├── Tokenizador próprio
│   ├── Word Embeddings treinados do zero
│   ├── Análise sintática e semântica
│   └── Geração de texto
├── Sistema de Aprendizado Autônomo
│   ├── Crawler Web inteligente
│   ├── Extrator de conhecimento
│   └── Validação de informações
└── API REST + Frontend
```

## 📦 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Passos de Instalação

1. **Clone o repositório ou navegue até a pasta do projeto:**
   ```bash
   cd /workspace
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Execute o servidor:**
   ```bash
   python -m src.api.server
   ```

4. **Acesse a interface web:**
   Abra seu navegador em `http://localhost:8000`

## 🚀 Uso

### Via Interface Web

A interface web oferece:
- **Chat**: Conversação em tempo real com o L.U.C.K.E.D
- **Memória**: Visualização e gerenciamento das memórias
- **Aprendizado**: Controle do aprendizado autônomo
- **Estatísticas**: Métricas do sistema

### Via API

#### Enviar mensagem para o chat:
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "mensagem": "O que é inteligência artificial?",
    "estilo": "neutro",
    "modo_raciocinio": "cot"
  }'
```

#### Obter estatísticas da memória:
```bash
curl "http://localhost:8000/memoria/estatisticas"
```

#### Aprender de uma URL:
```bash
curl -X POST "http://localhost:8000/aprendizado/url" \
  -F "url=https://exemplo.com/artigo" \
  -F "categoria=tecnologia"
```

### Via Código Python

```python
from src.core.memory import get_sistema_memoria
from src.core.reasoning import get_motor_raciocinio
from src.nlp import get_sistema_nlp

# Inicializa sistemas
memoria = get_sistema_memoria()
raciocinio = get_motor_raciocinio()
nlp = get_sistema_nlp()

# Processa texto
resultado = nlp.processar("Olá, como vai você?")
print(f"Intenção: {resultado['intencao']['intencao_principal']}")
print(f"Sentimento: {resultado['sentimento']['sentimento']}")

# Executa raciocínio
resposta = raciocinio.raciocinar(
    "Qual é a raiz quadrada de 144?",
    modo="reflexivo"
)
print(f"Resposta: {resposta['conclusao']}")

# Armazena na memória
memoria.adicionar_interacao(
    entrada="Pergunta sobre matemática",
    resposta=resposta['conclusao']
)
```

## 🧪 Testes

Execute os testes automatizados:

```bash
python -m tests.test_system
```

## 📁 Estrutura de Arquivos

```
/workspace
├── Memoria/                    # Armazenamento de dados
│   ├── conhecimento/           # Conhecimento extraído
│   ├── indices/                # Índices de busca
│   ├── logs/                   # Logs do sistema
│   ├── embeddings/             # Word embeddings
│   └── modelos/                # Modelos treinados
├── src/
│   ├── core/
│   │   ├── memory.py           # Sistema de memória
│   │   ├── reasoning.py        # Motor de raciocínio
│   │   └── learning.py         # Sistema de aprendizado
│   ├── nlp/
│   │   └── __init__.py         # Processamento de linguagem
│   ├── api/
│   │   └── server.py           # API REST
│   └── __init__.py
├── frontend/
│   ├── index.html              # Interface web
│   ├── styles.css              # Estilos
│   └── app.js                  # JavaScript
├── tests/
│   └── test_system.py          # Testes automatizados
├── requirements.txt            # Dependências
└── README.md                   # Este arquivo
```

## 🔧 Configuração

### Variáveis de Ambiente (Opcional)

```bash
export LUCKED_PORT=8000
export LUCKED_HOST=0.0.0.0
export LUCKED_MEMORIA_PATH=./Memoria
```

## 📊 Métricas de Inteligência

O L.U.C.K.E.D é capaz de:

1. **Compreensão**: Entender perguntas complexas e ambíguas
2. **Raciocínio**: Resolver problemas lógicos e matemáticos
3. **Criatividade**: Gerar ideias originais e conteúdo criativo
4. **Memória**: Lembrar de conversas anteriores
5. **Aprendizado**: Aprender novas informações continuamente
6. **Adaptação**: Ajustar estilo conforme o usuário
7. **Autonomia**: Tomar decisões sem supervisão
8. **Transparência**: Explicar como chegou a conclusões

## 🎨 Identidade Visual

- **Cores**: Roxo (#764ba2), Azul (#667eea), Verde (#238636)
- **Logo**: Cérebro estilizado com circuitos
- **Tom de voz**: Profissional, acessível, confiante, humilde

## 📝 Exemplos de Uso

### Conversação
```
Usuário: Olá, quem é você?
L.U.C.K.E.D: Olá! Sou o L.U.C.K.E.D, uma inteligência artificial 
autônoma e proprietária. Fui construída do zero usando algoritmos 
proprietários de processamento de linguagem natural e raciocínio 
cognitivo. Como posso ajudar você hoje?
```

### Raciocínio Matemático
```
Usuário: Resolva: se x + 5 = 12, qual é o valor de x?
L.U.C.K.E.D: [Processo Chain-of-Thought]
1. Equação original: x + 5 = 12
2. Para isolar x, subtraio 5 de ambos os lados
3. x = 12 - 5
4. x = 7

Resposta: O valor de x é 7.
```

### Aprendizado
```
Usuário: Aprenda isto: Python é uma linguagem de programação 
criada por Guido van Rossum em 1991.
L.U.C.K.E.D: [Extrai fatos e armazena na memória semântica]
Conhecimento aprendido e consolidado! Agora sei que:
- Python é uma linguagem de programação
- Foi criada por Guido van Rossum
- Ano de criação: 1991
```

## ⚠️ Limitações

Como sistema construído do zero sem modelos pré-treinados:

- O vocabulário inicial é limitado
- Os embeddings precisam ser treinados com corpus específico
- O conhecimento é adquirido gradualmente através do aprendizado
- Performance pode variar dependendo da complexidade da tarefa

## 🤝 Contribuição

Contribuições são bem-vindas! Para contribuir:

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Crie um Pull Request

## 📄 Licença

Este projeto é proprietário e desenvolvido independentemente.

## 🙏 Agradecimentos

Desenvolvido com ❤️ usando matemática pura, algoritmos proprietários 
e muito café.

---

**L.U.C.K.E.D** - Inteligência Artificial Autônoma e Proprietária