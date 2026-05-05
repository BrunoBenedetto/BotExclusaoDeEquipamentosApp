import getpass
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# puxar planilha em excel 
arquivoPlanilha = "tombamentos_modelo.xlsx" 
df = pd.read_excel(arquivoPlanilha, dtype={'TOMBAMENTO': str})
listaTombamentos = df['TOMBAMENTO'].dropna().tolist()

# inicialização do navegador com selenium e webdrive
opcoes = Options()
navegador = webdriver.Chrome(options=opcoes)
wait = WebDriverWait(navegador, 20)

# loop de login
while True:
    navegador.get("https://system.easyinventory.com.br/easy.jsp")
    
    user = input("Digite seu usuário: ")
    password = getpass.getpass("Digite sua senha: ")

    iframe = wait.until(EC.presence_of_element_located((By.ID, "ifrmMain")))
    navegador.switch_to.frame(iframe)

    wait.until(EC.element_to_be_clickable((By.ID, "login"))).send_keys(user)
    wait.until(EC.element_to_be_clickable((By.ID, "senha"))).send_keys(password)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.primary"))).click()

    navegador.switch_to.default_content()
    
    try:
        shortWait = WebDriverWait(navegador, 2)
        iframe = shortWait.until(EC.presence_of_element_located((By.ID, "ifrmMain")))
        navegador.switch_to.frame(iframe)
        shortWait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='usuarioBusca']")))
        print("Login realizado com sucesso!")
        break
    except TimeoutException:
        print("Usuário ou senha incorretos! Tente novamente.\n")

# ir para a tela de busca = lupa do easy
busca = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='usuarioBusca']")))
busca.click()

naoEncontrados = []

# loop de exclusão
print(f"\n Iniciando processamento de {len(listaTombamentos)} itens...")

for tombamento in listaTombamentos:
    tombamentoStr = str(tombamento).strip()
    print(f"Processando item: {tombamentoStr}...")

    campoBusca = wait.until(EC.element_to_be_clickable((By.ID, "idusuarioBuscaRegbusca")))
    campoBusca.clear()
    campoBusca.send_keys(tombamentoStr, Keys.ENTER)

    # verificar lista de resultados
    listaEncontrada = False
    try:
        tabela = WebDriverWait(navegador, 2).until(EC.presence_of_element_located((By.ID, "Equip13420Grid")))
        primeiraLinha = tabela.find_element(By.CSS_SELECTOR, "tbody tr:first-child")
        primeiraLinha.click()
        listaEncontrada = True
    except TimeoutException:
        pass

    excluido = False
    try:
        excluir = WebDriverWait(navegador, 2).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.danger")))
        excluir.click()
        navegador.switch_to.alert.accept()
        excluido = True
    except:
        pass

    if excluido:
        print(f"    Equipamento {tombamentoStr} excluído!")
        # ✅ só clica voltar se veio de uma lista
        if listaEncontrada:
            voltar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[onclick*='usuarioBusca']")))
            voltar.click()
    else:
        naoEncontrados.append(tombamentoStr)
        print(f"    Equipamento {tombamentoStr} não encontrado.")

# retorno dos equipamentos já excluídos
print("\n" + "="*30)

if naoEncontrados:
    print(f"Equipamentos não encontrados: {len(naoEncontrados)}")
    for t in naoEncontrados:
        print(f"   - {t}")
else:
    print("Operação concluída!")

# logout e encerrar
navegador.switch_to.default_content()
iframe = wait.until(EC.presence_of_element_located((By.ID, "ifrmMain")))
navegador.switch_to.frame(iframe)
wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='login']"))).click()

navegador.quit()