# [TÍTULO: Importação do Flask]
from flask import Flask, render_template, request, jsonify # Importa as ferramentas para criar o servidor web e lidar com requisições

# [TÍTULO: Importação do PyMuPDF]
import fitz # Importa a biblioteca fitz (PyMuPDF) para ler, analisar e extrair dados do arquivo PDF

# [TÍTULO: Importação de Expressões Regulares]
import re # Importa a biblioteca 're' para nos ajudar a limpar e separar as palavras da frase buscada

# [TÍTULO: Inicialização do App]
app = Flask(__name__) # Cria a aplicação Flask que vai rodar o nosso servidor local na sua máquina

# [TÍTULO: Rota Principal]
@app.route('/') # Define que a página inicial (caminho raiz '/') vai abrir a nossa interface
# [TÍTULO: Função da Página Inicial]
def index(): # Cria a função que é acionada assim que acessamos a página principal no navegador
    # [TÍTULO: Renderização do HTML]
    return render_template('index.html') # Carrega e envia o arquivo index.html (da pasta templates) para a tela

# [TÍTULO: Rota de Busca no PDF]
@app.route('/buscar', methods=['POST']) # Cria a rota '/buscar' que aceita recebimento de arquivos e dados (método POST)
# [TÍTULO: Função de Busca Inteligente]
def buscar_no_pdf(): # Inicia a função responsável por ler o PDF e procurar a palavra-chave

    # [TÍTULO: Validação do Arquivo]
    if 'pdf_file' not in request.files: # Verifica se o HTML enviou de fato um arquivo PDF na requisição
        # [TÍTULO: Retorno de Erro de Arquivo]
        return jsonify({'erro': 'Nenhum arquivo enviado'}), 400 # Devolve um erro avisando que o arquivo está faltando

    # [TÍTULO: Validação do Termo de Busca]
    if 'termo' not in request.form: # Verifica se a palavra ou frase a ser buscada foi preenchida
        # [TÍTULO: Retorno de Erro de Termo]
        return jsonify({'erro': 'Nenhum termo de busca enviado'}), 400 # Devolve um erro avisando que faltou digitar o que buscar

    # [TÍTULO: Captura do Arquivo]
    pdf_file = request.files['pdf_file'] # Guarda o arquivo PDF recebido na variável 'pdf_file'
    # [TÍTULO: Captura e Padronização do Termo]
    termo_original = request.form['termo'].lower() # Pega a frase buscada e transforma tudo em minúsculo para facilitar a comparação

    # [TÍTULO: Separação das Palavras-Chave]
    palavras_chave = [p for p in re.split(r'\W+', termo_original) if len(p) > 2] # Divide a frase em palavras soltas, ignorando pontuações e palavras curtas como 'de' ou 'a'

    # [TÍTULO: Verificação de Palavras Curtas]
    if not palavras_chave: # Se a pessoa buscou apenas uma palavra muito curta e a lista ficou vazia
        # [TÍTULO: Resgate da Palavra Curta]
        palavras_chave = [termo_original.strip()] # Usa exatamente o que a pessoa digitou, ignorando a regra de tamanho

    # [TÍTULO: Abertura do PDF em Memória]
    documento = fitz.open(stream=pdf_file.read(), filetype="pdf") # Usa o PyMuPDF para abrir o PDF direto da memória

    # [TÍTULO: Criação da Lista de Resultados]
    resultados = [] # Cria uma lista em branco que vai acumular todos os blocos encontrados

    # [TÍTULO: Inicialização do Contador]
    contador = 1 # Define o número inicial para enumerar os trechos (Trecho 1, Trecho 2, etc.)

    # [TÍTULO: Loop de Varredura de Páginas]
    for num_pagina in range(len(documento)): # Inicia um laço de repetição para percorrer cada página do documento PDF
        # [TÍTULO: Carregamento da Página Atual]
        pagina = documento.load_page(num_pagina) # Carrega a página correspondente ao número do laço atual
        
        # [TÍTULO: Extração de Blocos de Texto]
        blocos = pagina.get_text("blocks") # Extrai todo o conteúdo da página já fatiado em parágrafos com suas coordenadas
        
        # [TÍTULO: Loop de Processamento dos Blocos]
        for bloco in blocos: # Inicia a análise de cada parágrafo isoladamente
            # [TÍTULO: Desempacotamento dos Dados do Bloco]
            x0, y0, x1, y1, texto_bloco, block_no, block_type = bloco # Separa as coordenadas, o texto e o tipo do bloco
            
            # [TÍTULO: Filtro de Imagens e Desenhos]
            if block_type != 0: # Verifica se o bloco não é texto (tipo 0 é texto, outros tipos são imagens/desenhos)
                # [TÍTULO: Pulo de Bloco Inválido]
                continue # Ignora este bloco e passa para o próximo
                
            # [TÍTULO: Padronização do Texto do Bloco]
            texto_limpo = texto_bloco.lower() # Transforma todo o parágrafo do PDF em minúsculo para comparar
            
            # [TÍTULO: Verificação de Correspondência]
            if all(palavra in texto_limpo for palavra in palavras_chave): # Verifica se TODAS as nossas palavras-chave existem dentro deste mesmo parágrafo
                
                # [TÍTULO: Montagem do Bloco de Resultado]
                resultados.append({ # Adiciona um novo conjunto de informações na lista de resultados
                    # [TÍTULO: Atribuição da Numeração]
                    'trecho_num': contador, # Salva o identificador numérico deste trecho
                    # [TÍTULO: Atribuição da Página]
                    'pagina': num_pagina + 1, # Salva a página onde o trecho está
                    # [TÍTULO: Atribuição das Coordenadas do Parágrafo]
                    'coordenadas': [x0, y0, x1, y1], # Salva as coordenadas do parágrafo INTEIRO
                    # [TÍTULO: Atribuição do Texto Explicativo]
                    'contexto': texto_bloco.replace('\n', ' ').strip() # Salva o parágrafo inteiro como contexto
                }) # Encerra o bloco deste resultado
                
                # [TÍTULO: Incremento do Contador]
                contador += 1 # Soma 1 ao contador

    # [TÍTULO: Retorno Final dos Dados]
    return jsonify({'resultados': resultados}) # Pega toda a lista de resultados, converte para o formato JSON e envia de volta para a tela

# [TÍTULO: Verificação de Execução do Script]
if __name__ == '__main__': # Garante que o servidor só vai rodar se este arquivo for executado diretamente
    # [TÍTULO: Ativação do Servidor Local]
    app.run(debug=True) # Liga o servidor Flask
