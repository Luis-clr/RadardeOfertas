import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

def buscar_precos_kabum_selenium(produto):

    
    # Formata o nome do produto para a URL
    produto_formatado = produto.replace(' ', '+')
    url = f"https://www.kabum.com.br/busca/{produto_formatado}"
    print(f"Buscando por '{produto}' na KaBuM!...")
    print(f"URL: {url}\n")

    # Configurações do Selenium para rodar o Chrome
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Roda o Chrome em modo "invisível", sem abrir a janela
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    # Inicializa o WebDriver (ele vai baixar o driver do Chrome se necessário)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        # Abre a URL no navegador controlado pelo Selenium
        driver.get(url)

        # Espera alguns segundos para garantir que o JavaScript carregue os produtos.
        # Este valor pode precisar de ajuste dependendo da sua internet.
        time.sleep(5) 

        # Pega o HTML da página DEPOIS que o JavaScript foi executado
        html_content = driver.page_source
        
        # Usa o BeautifulSoup para analisar o HTML obtido
        soup = BeautifulSoup(html_content, 'html.parser')

        # Agora, a busca pelos elementos é a mesma de antes.
        # ATENÇÃO: A classe 'productCard' pode mudar se a KaBuM! atualizar o site.
        cards_produtos = soup.find_all('article', class_='productCard')
        
        if not cards_produtos:
            print("Nenhum produto encontrado. O site pode ter mudado sua estrutura ou bloqueado o acesso.")
            return []

        resultados = []
        for card in cards_produtos:
            # Pega o nome do produto
            nome_tag = card.find('span', class_='nameCard')
            nome = nome_tag.text.strip() if nome_tag else "Nome não encontrado"

            # Pega o preço do produto
            preco_tag = card.find('span', class_='priceCard')
            preco_str = preco_tag.text.strip() if preco_tag else "Preço não encontrado"
            
            # Pega o link do produto
            link_tag = card.find('a', class_='productLink')
            link = "https://www.kabum.com.br" + link_tag['href'] if link_tag else "Link não encontrado"

            # Limpa o preço para pegar apenas os números
            preco_limpo = re.sub(r'[^\d,]', '', preco_str).replace(',', '.')
            try:
                preco_float = float(preco_limpo)
            except (ValueError, TypeError):
                preco_float = 0.0

            resultados.append({
                "loja": "KaBuM!",
                "nome": nome,
                "preco_str": preco_str,
                "preco_float": preco_float,
                "link": link
            })
        
        return resultados

    finally:
        # É muito importante fechar o navegador ao final
        driver.quit()


def menu_principal():
    """
    Função principal que gerencia o menu e o fluxo do programa.
    """
    resultados_busca = []
    produto_mais_barato = None
    produto_desejado_atual = ""

    while True:
        # Apresenta o menu de opções
        print("\n========== MENU DE OPÇÕES ==========")
        print("1 - Buscar um novo produto")
        print("2 - Listar descrição do produto mais barato")
        print("3 - Mostrar todos os preços encontrados")
        print("99 - Varrer todos os produtos (Em desenvolvimento)")
        print("0 - Sair")
        print("====================================")
        
        opcao = input("Digite a opção desejada: ")

        if opcao == '1':
            produto_desejado = input("\nDigite o nome do produto: ")
            if not produto_desejado:
                print("Nome do produto não pode ser vazio.")
                continue

            produto_desejado_atual = produto_desejado
            resultados_brutos = buscar_precos_kabum_selenium(produto_desejado_atual)
            
            if resultados_brutos:
                # Filtra os resultados para garantir que o nome do produto corresponde à busca
                palavras_chave = produto_desejado.lower().split()
                resultados_filtrados = [
                    p for p in resultados_brutos 
                    if all(chave in p['nome'].lower() for chave in palavras_chave)
                ]

                if not resultados_filtrados:
                    print(f"\nNenhum resultado relevante encontrado para '{produto_desejado_atual}'.")
                    produto_mais_barato = None
                    resultados_busca = []
                    continue

                # Ordena a lista filtrada por preço
                resultados_busca = sorted(resultados_filtrados, key=lambda x: x['preco_float'])
                produto_mais_barato = resultados_busca[0]
                
                print("\n--- BUSCA CONCLUÍDA ---")
                print(f"Encontrados {len(resultados_busca)} produtos relevantes para '{produto_desejado_atual}'.")
                print("\n--- PRODUTO COM MENOR PREÇO ---")
                print(f"Produto: {produto_mais_barato['nome']}")
                print(f"Preço..: {produto_mais_barato['preco_str']}")
                print("-" * 40)
            else:
                # Se a busca não retornar nada
                resultados_busca = []
                produto_mais_barato = None
        
        elif opcao == '2':
            if produto_mais_barato:
                descricao = buscar_descricao_produto(produto_mais_barato['link'])
                print("\n--- DESCRIÇÃO DO PRODUTO MAIS BARATO ---")
                print(f"Produto: {produto_mais_barato['nome']}")
                print("-" * 20)
                print(descricao)
                print("-" * 40)
            else:
                print("\nVocê precisa buscar um produto primeiro (Opção 1).")

        elif opcao == '3':
            if resultados_busca:
                print(f"\n--- TODOS OS PREÇOS ENCONTRADOS PARA '{produto_desejado_atual}' ---")
                for i, produto in enumerate(resultados_busca):
                    print(f"{i+1:2d} - Preço: {produto['preco_str']:>15} | Produto: {produto['nome']}")
                
                if len(resultados_busca) > 5:
                    print(f"\n... e mais {len(resultados_busca) - 5} outros resultados.")
            else:
                print("\nVocê precisa buscar um produto primeiro (Opção 1).")

        elif opcao == '99':
            print("\nFunção ainda em desenvolvimento.")

        elif opcao == '0':
            print("\nObrigado por usar o programa! Até logo!")
            break
            
        else:
            print("\nOpção inválida. Por favor, escolha uma das opções do menu.")

def buscar_descricao_produto(url):

    print(f"\nBuscando descrição do produto em: {url}")
    
    # Configurações do Selenium para rodar o Chrome
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Roda o Chrome em modo "invisível", sem abrir a janela
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        driver.get(url)
        time.sleep(3) # Espera para a descrição carregar
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Procura pela div com o ID 'descriptionSection'
        secao_descricao = soup.find('div', id='descriptionSection')
        
        if secao_descricao:
            # Pega todo o texto de dentro da div, limpando espaços extras
            return secao_descricao.get_text(separator='\n', strip=True)
        else:
            return "A seção de descrição com o ID 'descriptionSection' não foi encontrada."

    finally:
        driver.quit()

if __name__ == "__main__":
    menu_principal()