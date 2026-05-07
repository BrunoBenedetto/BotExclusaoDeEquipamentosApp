import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import pandas as pd
import sys
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# ✅ Resolve caminhos dos arquivos embutidos (logo, ícone)
def caminho(arquivo):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, arquivo)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), arquivo)

# ✅ Sempre lê a planilha da pasta onde o .exe está (editável pelo usuário)
def caminhoPlanilha(arquivo):
    if getattr(sys, 'frozen', False):
        return os.path.join(os.path.dirname(sys.executable), arquivo)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), arquivo)

def executar_automacao(user, password, log):
    log("📂 Lendo planilha...")
    try:
        arquivoPlanilha = caminhoPlanilha("tombamentos_modelo.xlsx")
        df = pd.read_excel(arquivoPlanilha, dtype={'TOMBAMENTO': str})
        listaTombamentos = df['TOMBAMENTO'].dropna().tolist()
        log(f"📂 Planilha lida! {len(listaTombamentos)} tombamentos encontrados.")
    except Exception as e:
        log(f"❌ Erro ao ler planilha: {e}")
        return

    log("🌐 Iniciando Chrome...")
    try:
        opcoes = Options()
        opcoes.add_argument("--no-sandbox")
        opcoes.add_argument("--disable-dev-shm-usage")
        opcoes.add_argument("--disable-gpu")
        opcoes.add_argument("--remote-debugging-port=9222")
        navegador = webdriver.Chrome(options=opcoes)
        log("🌐 Chrome iniciado!")
    except Exception as e:
        log(f"❌ Erro ao iniciar Chrome: {e}")
        return

    wait = WebDriverWait(navegador, 20)

    try:
        log("🌐 Abrindo sistema...")
        navegador.get("https://system.easyinventory.com.br/easy.jsp")
        log("🌐 Página carregada!")

        iframe = wait.until(EC.presence_of_element_located((By.ID, "ifrmMain")))
        navegador.switch_to.frame(iframe)

        wait.until(EC.element_to_be_clickable((By.ID, "login"))).send_keys(user)
        wait.until(EC.element_to_be_clickable((By.ID, "senha"))).send_keys(password)
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.primary"))).click()

        navegador.switch_to.default_content()

        try:
            shortWait = WebDriverWait(navegador, 3)
            iframe = shortWait.until(EC.presence_of_element_located((By.ID, "ifrmMain")))
            navegador.switch_to.frame(iframe)
            shortWait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='usuarioBusca']")))
            log("✅ Login realizado com sucesso!")
        except TimeoutException:
            log("❌ Usuário ou senha incorretos!")
            navegador.quit()
            return

        busca = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='usuarioBusca']")))
        busca.click()

        naoEncontrados = []
        excluidos = []

        log(f"\n    Iniciando processamento de {len(listaTombamentos)} itens...")

        for tombamento in listaTombamentos:
            tombamentoStr = str(tombamento).strip()
            log(f"Processando: {tombamentoStr}...")

            campoBusca = wait.until(EC.element_to_be_clickable((By.ID, "idusuarioBuscaRegbusca")))
            campoBusca.clear()
            campoBusca.send_keys(tombamentoStr, Keys.ENTER)

            # ✅ Verifica se retornou lista de resultados
            listaEncontrada = False
            try:
                tabela = WebDriverWait(navegador, 1).until(EC.presence_of_element_located((By.ID, "Equip13420Grid")))
                primeiraLinha = tabela.find_element(By.CSS_SELECTOR, "tbody tr[role='row']")
                primeiraLinha.click()
                listaEncontrada = True
                log(f"    📋 Lista encontrada, aguardando tela de detalhe...")
                WebDriverWait(navegador, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.danger")))
                log(f"    📋 Tela de detalhe carregada!")
            except TimeoutException:
                pass

            excluido = False
            try:
                excluir = WebDriverWait(navegador, 3).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.danger")))
                excluir.click()
                navegador.switch_to.alert.accept()
                excluido = True
            except:
                pass

            if excluido:
                excluidos.append(tombamentoStr)
                log(f"    ✅ Equipamento {tombamentoStr} excluído!")
                if listaEncontrada:
                    try:
                        voltar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[onclick*='usuarioBusca']")))
                        voltar.click()
                        log(f"    🔄 Voltou para busca!")
                    except Exception:
                        log(f"    ⚠️ Botão voltar não encontrado, continuando...")
            else:
                naoEncontrados.append(tombamentoStr)
                log(f"    ⚠️  Equipamento {tombamentoStr} não encontrado.")

        log("\n" + "=" * 40)
        log(f"✅ Equipamentos excluídos com sucesso: {len(excluidos)}")
        if naoEncontrados:
            log(f"⚠️  Equipamentos não encontrados: {len(naoEncontrados)}")
            for t in naoEncontrados:
                log(f"   - {t}")

        navegador.switch_to.default_content()
        iframe = wait.until(EC.presence_of_element_located((By.ID, "ifrmMain")))
        navegador.switch_to.frame(iframe)
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='login']"))).click()
        log("🔒 Logout efetuado.")
        navegador.quit()

    except Exception as e:
        log(f"❌ Erro inesperado: {e}")
        navegador.quit()


# ===================== INTERFACE =====================

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Easy Inventory — Exclusão Equipamentos")
        self.root.geometry("600x700")
        self.root.minsize(480, 550)
        self.root.configure(bg="#1a1a2e")
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#16213e", pady=18)
        header.pack(fill="x")

        try:
            from PIL import Image, ImageTk
            img = Image.open(caminho("easyLogoPng.png")).resize((250, 98), Image.LANCZOS)
            self._logo_img = ImageTk.PhotoImage(img)
            tk.Label(header, image=self._logo_img, bg="#16213e").pack()
        except Exception:
            logo_canvas = tk.Canvas(header, width=64, height=64, bg="#16213e", highlightthickness=0)
            logo_canvas.pack()
            logo_canvas.create_oval(4, 4, 60, 60, fill="#0f3460", outline="#e94560", width=2)
            logo_canvas.create_text(32, 32, text="EI", fill="#e94560", font=("Consolas", 20, "bold"))

        tk.Label(
            header, text="Exclusão de Equipamentos", bg="#16213e",
            fg="#ffffff", font=("Consolas", 17, "bold")
        ).pack(pady=(6, 0))

        form = tk.Frame(self.root, bg="#1a1a2e", padx=40, pady=20)
        form.pack(fill="x")

        self._label(form, "Usuário").pack(anchor="w")
        self.entryUser = self._entry(form)
        self.entryUser.pack(fill="x", pady=(2, 12))

        self._label(form, "Senha").pack(anchor="w")
        self.entryPassword = self._entry(form, show="●")
        self.entryPassword.pack(fill="x", pady=(2, 20))

        self.btnIniciar = tk.Button(
            form, text="INICIAR...",
            bg="#32B352", fg="#ffffff",
            font=("Consolas", 11, "bold"),
            activebackground="#32B352", activeforeground="#fff",
            relief="flat", cursor="hand2", pady=10,
            command=self.iniciar
        )
        self.btnIniciar.pack(fill="x")

        logFrame = tk.Frame(self.root, bg="#1a1a2e", padx=40, pady=0)
        logFrame.pack(fill="both", expand=True, pady=(0, 20))

        logHeader = tk.Frame(logFrame, bg="#1a1a2e")
        logHeader.pack(fill="x", pady=(10, 4))

        tk.Label(
            logHeader, text="▐ Logs:",
            bg="#1a1a2e", fg="#32B352", font=("Consolas", 9, "bold")
        ).pack(side="left")

        self.logBox = scrolledtext.ScrolledText(
            logFrame,
            bg="#0a0a14", fg="#c8d0e0",
            font=("Consolas", 9),
            relief="flat", bd=0,
            insertbackground="#ffffff",
            state="disabled",
            wrap="word"
        )
        self.logBox.pack(fill="both", expand=True)

        self.logBox.tag_config("ok",     foreground="#a8ff78")
        self.logBox.tag_config("erro",   foreground="#ff6b6b")
        self.logBox.tag_config("aviso",  foreground="#ffd93d")
        self.logBox.tag_config("info",   foreground="#74b9ff")
        self.logBox.tag_config("neutro", foreground="#8892a4")
        self.logBox.tag_config("lock",   foreground="#a29bfe")

    def _label(self, parent, text):
        return tk.Label(
            parent, text=text, bg="#1a1a2e",
            fg="#8892a4", font=("Consolas", 9, "bold")
        )

    def _entry(self, parent, show=None):
        e = tk.Entry(
            parent,
            bg="#0f3460", fg="#ffffff",
            font=("Consolas", 11),
            relief="flat", bd=6,
            insertbackground="#ffffff",
            show=show
        )
        return e

    def log(self, msg):
        def _insert():
            self.logBox.configure(state="normal")
            if "✅" in msg or "sucesso" in msg.lower():
                tag = "ok"
            elif "❌" in msg or "erro" in msg.lower() or "incorretos" in msg.lower():
                tag = "erro"
            elif "⚠️" in msg or "não encontrado" in msg.lower():
                tag = "aviso"
            elif "🔒" in msg:
                tag = "lock"
            elif "🚀" in msg:
                tag = "info"
            elif "=" in msg:
                tag = "neutro"
            else:
                tag = "neutro"
            self.logBox.insert("end", msg + "\n", tag)
            self.logBox.see("end")
            self.logBox.configure(state="disabled")
        self.root.after(0, _insert)

    def iniciar(self):
        user = self.entryUser.get().strip()
        password = self.entryPassword.get().strip()

        if not user or not password:
            messagebox.showwarning("Atenção", "Preencha usuário e senha.")
            return

        self.btnIniciar.configure(state="disabled", text="PROCESSANDO...")
        self.log("=" * 40)
        self.log(f"Iniciando sessão para: {user}")

        def tarefa():
            executar_automacao(user, password, self.log)
            self.root.after(0, lambda: self.btnIniciar.configure(state="normal", text="INICIAR..."))

        threading.Thread(target=tarefa, daemon=True).start()


# ===================== MAIN =====================

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()