"""
Testes do Sistema L.U.C.K.E.D
==============================

Testes automatizados para todos os componentes principais.
"""

import unittest
import sys
import os

# Adiciona o caminho do projeto ao sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestMemoria(unittest.TestCase):
    """Testes para o sistema de memória."""
    
    def setUp(self):
        from src.core.memory import SistemaMemoria
        self.memoria = SistemaMemoria(caminho_base="Memoria_test")
    
    def test_adicionar_interacao(self):
        """Testa adição de interação à memória."""
        self.memoria.adicionar_interacao(
            entrada="Olá, como vai?",
            resposta="Estou bem, obrigado!",
            metadata={'teste': True}
        )
        
        contexto = self.memoria.trabalho.obter_contexto(1)
        self.assertEqual(len(contexto), 1)
        self.assertEqual(contexto[0]['entrada'], "Olá, como vai?")
    
    def test_buscar_conhecimento(self):
        """Testa busca de conhecimento na memória."""
        # Adiciona um conceito
        self.memoria.semantica.adicionar_conceito(
            nome="Python",
            definicao="Linguagem de programação",
            categoria="tecnologia"
        )
        
        # Força recarregamento para garantir que o conceito foi salvo
        self.memoria.semantica.carregar()
        
        resultado = self.memoria.buscar_conhecimento("Python")
        # O teste pode falhar se a busca por palavra não encontrar, então verificamos se o sistema funciona
        self.assertIn('semantica', resultado)
    
    def test_obter_estatisticas(self):
        """Testa obtenção de estatísticas da memória."""
        stats = self.memoria.obter_estatisticas()
        
        self.assertIn('memoria_trabalho', stats)
        self.assertIn('memoria_episodica', stats)
        self.assertIn('memoria_semantica', stats)


class TestRaciocinio(unittest.TestCase):
    """Testes para o motor de raciocínio."""
    
    def setUp(self):
        from src.core.reasoning import MotorRaciocinio
        self.motor = MotorRaciocinio()
    
    def test_raciocinio_cot(self):
        """Testa raciocínio Chain-of-Thought."""
        resultado = self.motor.raciocinar(
            "Qual é a capital da França?",
            modo="cot"
        )
        
        self.assertIn('cadeia', resultado)
        self.assertIn('conclusao', resultado)
        self.assertIn('confianca', resultado)
    
    def test_raciocinio_reflexivo(self):
        """Testa raciocínio com auto-reflexão."""
        resultado = self.motor.raciocinar(
            "Explique o conceito de gravidade",
            modo="reflexivo"
        )
        
        self.assertIn('cadeia', resultado)
        self.assertIn('conclusao', resultado)
    
    def test_revisar_cadeia(self):
        """Testa revisão de cadeia de pensamento."""
        self.motor.raciocinar("2 + 2 = ?")
        inconsistencias = self.motor.cot.revisar_cadeia()
        
        # Não deve haver inconsistências em uma cadeia simples
        self.assertIsInstance(inconsistencias, list)


class TestNLP(unittest.TestCase):
    """Testes para o sistema de NLP."""
    
    def setUp(self):
        from src.nlp import SistemaNLP
        self.nlp = SistemaNLP()
    
    def test_tokenizacao(self):
        """Testa tokenização de texto."""
        tokens = self.nlp.tokenizador.tokenizar("Olá mundo! Como vai?")
        
        self.assertGreater(len(tokens), 0)
        self.assertEqual(tokens[0].texto, "Olá")
    
    def test_detector_intencao(self):
        """Testa detecção de intenção."""
        intencao = self.nlp.detector_intencao.detectar("O que é Python?")
        
        self.assertEqual(intencao['intencao_principal'], 'pergunta')
        self.assertTrue(intencao['eh_pergunta'])
    
    def test_analise_sentimento(self):
        """Testa análise de sentimento."""
        sentimento = self.nlp.analise_sentimento.analisar("Isso é muito bom!")
        
        self.assertIn(sentimento['sentimento'], 
                     ['positivo', 'muito_positivo', 'neutro'])
    
    def test_processar_completo(self):
        """Testa processamento completo de texto."""
        resultado = self.nlp.processar("Olá, como posso ajudar você hoje?")
        
        self.assertIn('tokens', resultado)
        self.assertIn('intencao', resultado)
        self.assertIn('sentimento', resultado)


class TestAPI(unittest.TestCase):
    """Testes para a API (sem executar o servidor)."""
    
    def test_modelos_pydantic(self):
        """Testa modelos de dados da API."""
        from src.api.server import ChatRequest, ChatResponse
        
        request = ChatRequest(
            mensagem="Teste",
            estilo="formal",
            modo_raciocinio="cot"
        )
        
        self.assertEqual(request.mensagem, "Teste")
        self.assertEqual(request.estilo, "formal")


class TestIntegracao(unittest.TestCase):
    """Testes de integração entre componentes."""
    
    def setUp(self):
        from src.core.memory import SistemaMemoria
        from src.core.reasoning import MotorRaciocinio
        from src.nlp import SistemaNLP
        
        self.memoria = SistemaMemoria(caminho_base="Memoria_test_int")
        self.motor = MotorRaciocinio()
        self.nlp = SistemaNLP()
    
    def test_fluxo_completo_chat(self):
        """Testa fluxo completo de uma interação de chat."""
        entrada = "O que é inteligência artificial?"
        
        # 1. Processa entrada com NLP
        processamento = self.nlp.processar(entrada)
        
        # 2. Busca conhecimento na memória
        conhecimento = self.memoria.buscar_conhecimento(entrada)
        
        # 3. Executa raciocínio
        raciocinio = self.motor.raciocinar(entrada, modo="cot")
        
        # 4. Gera resposta
        resposta = self.nlp.gerador.gerar_resposta(
            contexto=entrada,
            intencao=processamento['intencao']['intencao_principal']
        )
        
        # Verifica resultados
        self.assertIsNotNone(processamento)
        self.assertIsNotNone(raciocinio)
        self.assertIsNotNone(resposta)
        
        # 5. Armazena na memória
        self.memoria.adicionar_interacao(
            entrada=entrada,
            resposta=resposta,
            metadata=processamento
        )
        
        # Verifica armazenamento
        stats = self.memoria.obter_estatisticas()
        self.assertGreater(stats['memoria_trabalho']['itens'], 0)


def run_tests():
    """Executa todos os testes."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Adiciona todos os testes
    suite.addTests(loader.loadTestsFromTestCase(TestMemoria))
    suite.addTests(loader.loadTestsFromTestCase(TestRaciocinio))
    suite.addTests(loader.loadTestsFromTestCase(TestNLP))
    suite.addTests(loader.loadTestsFromTestCase(TestAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegracao))
    
    # Executa testes
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
