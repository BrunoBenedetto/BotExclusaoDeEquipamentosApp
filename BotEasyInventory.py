import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import pandas as pd
import sys
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# Logo e ícone embutidos 
def caminho(arquivo):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, arquivo)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), arquivo)

# Leitura da planilha
def caminhoPlanilha(arquivo):
    if getattr(sys, 'frozen', False):
        return os.path.join(os.path.dirname(sys.executable), arquivo)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), arquivo)

# Automação principal de exclusão de tombamentos
def executar_automacao(user, password, log, pauseEvent, arquivoPlanilha, salvarLog):
    log("📂 Lendo planilha...")
    try:
        df = pd.read_excel(arquivoPlanilha, dtype={'TOMBAMENTO': str})
        listaTombamentos = df['TOMBAMENTO'].dropna().tolist()
        log(f"📂 Planilha lida! {len(listaTombamentos)} tombamentos encontrados.")
    except Exception as e:
        log(f"❌ Erro ao ler planilha: {e}")
        return

    log("   Iniciando ...")
    try:
        opcoes = Options()
        opcoes.add_argument("--no-sandbox")
        opcoes.add_argument("--disable-dev-shm-usage")
        opcoes.add_argument("--disable-gpu")
        opcoes.add_argument("--remote-debugging-port=9222")
        navegador = webdriver.Chrome(options=opcoes)
    except Exception as e:
        log(f"❌ Falha ao iniciar Chrome: {e}")
        return

    wait = WebDriverWait(navegador, 20)
    try:
        log("   Abrindo sistema...")
        navegador.get("https://system.easyinventory.com.br/easy.jsp")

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
            # Verifica se está pausado antes de cada tombamento
            if not pauseEvent.is_set():
                log("⏸️  Processo pausado. Aguardando...")
                pauseEvent.wait()
                log("▶️  Processo retomado!")

            tombamentoStr = str(tombamento).strip()
            log(f"Processando: {tombamentoStr}...")

            campoBusca = wait.until(EC.element_to_be_clickable((By.ID, "idusuarioBuscaRegbusca")))
            campoBusca.clear()
            campoBusca.send_keys(tombamentoStr, Keys.ENTER)

            listaEncontrada = False
            try:
                tabela = WebDriverWait(navegador, 2).until(EC.presence_of_element_located((By.ID, "Equip13420Grid")))
                primeiraLinha = tabela.find_element(By.CSS_SELECTOR, "tbody tr[role='row']")
                primeiraLinha.click()
                listaEncontrada = True
                WebDriverWait(navegador, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.danger")))
            except TimeoutException:
                pass

            excluido = False
            try:
                excluir = WebDriverWait(navegador, 2).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.button.danger")))
                excluir.click()
                navegador.switch_to.alert.accept()
                excluido = True
            except Exception:
                pass

            if excluido:
                excluidos.append(tombamentoStr)
                log(f"    ✅ Equipamento {tombamentoStr} excluído!")
                if listaEncontrada:
                    try:
                        voltar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[onclick*='usuarioBusca']")))
                        voltar.click()
                    except Exception:
                        log(f"    Elemento não encontrado, continuando...")
            else:
                naoEncontrados.append(tombamentoStr)
                log(f"    ⚠️  Equipamento {tombamentoStr} não encontrado.")

        # Relatório final
        log("\n" + "=" * 40)
        log(f"✅ Equipamentos excluídos com sucesso: {len(excluidos)}")
        for t in excluidos:
            log(f"   - {t}")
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
        salvarLog()

    except Exception as e:
        log(f"❌ Erro inesperado: {e}")
        navegador.quit()
        salvarLog()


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
        self.entryUser.bind("<Return>", lambda e: self.iniciar())

        self._label(form, "Senha").pack(anchor="w")
        self.entryPassword = self._entry(form, show="●")
        self.entryPassword.pack(fill="x", pady=(2, 20))
        self.entryPassword.bind("<Return>", lambda e: self.iniciar())

        #  Campo de seleção da planilha
        self._label(form, "Planilha de Tombamentos").pack(anchor="w")
        planilhaFrame = tk.Frame(form, bg="#1a1a2e")
        planilhaFrame.pack(fill="x", pady=(2, 20))

        self.entryPlanilha = tk.Entry(
            planilhaFrame,
            bg="#0f3460", fg="#8892a4",
            font=("Consolas", 9),
            relief="flat", bd=6,
            insertbackground="#ffffff",
        )
        self.entryPlanilha.pack(side="left", fill="x", expand=True)

        tk.Button(
            planilhaFrame, text="📂",
            bg="#0f3460", fg="#ffffff",
            font=("Consolas", 11),
            relief="flat", cursor="hand2",
            command=self.selecionarPlanilha
        ).pack(side="left", padx=(4, 0))

        self.btnIniciar = tk.Button(
            form, text="INICIAR",
            bg="#32B352", fg="#ffffff",
            font=("Consolas", 11, "bold"),
            activebackground="#32B352", activeforeground="#fff",
            relief="flat", cursor="hand2", pady=10,
            command=self.iniciar
        )
        self.btnIniciar.pack(fill="x")

        #  Botão de pause
        self.btnPause = tk.Button(
            form, text="PARAR",
            bg="#f84141", fg="#ffffff",
            font=("Consolas", 11, "bold"),
            activebackground="#f84141", activeforeground="#fff",
            relief="flat", cursor="hand2", pady=10,
            state="disabled",
            command=self.alternarPause
        )
        self.btnPause.pack(fill="x", pady=(8, 0))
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

    def selecionarPlanilha(self):
        arquivo = filedialog.askopenfilename(
            title="Selecionar planilha de tombamentos",
            filetypes=[("Arquivos Excel", "*.xlsx *.xls"), ("Todos os arquivos", "*.*")]
        )
        if arquivo:
            self.entryPlanilha.delete(0, "end")
            self.entryPlanilha.insert(0, arquivo)

    def salvarLog(self):
        try:
            conteudo = self.logBox.get("1.0", "end")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            if getattr(sys, 'frozen', False):
                pastaBase = os.path.dirname(sys.executable)
            else:
                pastaBase = os.path.dirname(os.path.abspath(__file__))

            #  Salva sempre na pasta logs
            pastaLogs = os.path.join(pastaBase, "logs")
            os.makedirs(pastaLogs, exist_ok=True)

            nomeArquivo = os.path.join(pastaLogs, f"log_{timestamp}.txt")
            with open(nomeArquivo, "w", encoding="utf-8") as f:
                f.write(conteudo)
            self.log(f"📄 Log salvo em: {nomeArquivo}")
        except Exception as e:
            self.log(f"❌ Erro ao salvar log: {e}")

    def iniciar(self):
        user = self.entryUser.get().strip()
        password = self.entryPassword.get().strip()
        arquivoPlanilha = self.entryPlanilha.get().strip()

        if not user or not password:
            messagebox.showwarning("Atenção", "Preencha usuário e senha.")
            return

        if not arquivoPlanilha or not os.path.exists(arquivoPlanilha):
            messagebox.showwarning("Atenção", "Selecione uma planilha válida.")
            return

        self.pauseEvent = threading.Event()
        self.pauseEvent.set()

        self.btnIniciar.configure(state="disabled", text="PROCESSANDO...")
        self.btnPause.configure(state="normal", text="PARAR")
        self.log("=" * 40)
        self.log(f"Sessão iniciada: {user}")

        def tarefa():
            executar_automacao(user, password, self.log, self.pauseEvent, arquivoPlanilha, self.salvarLog)
            self.root.after(0, lambda: self.btnIniciar.configure(state="normal", text="INICIAR"))
            self.root.after(0, lambda: self.btnPause.configure(state="disabled", text="PARAR"))

        threading.Thread(target=tarefa, daemon=True).start()

    def alternarPause(self):
        if self.pauseEvent.is_set():
            #  Pausa o processo
            self.pauseEvent.clear()
            self.btnPause.configure(text="▶ RETOMAR", bg="#2e86de")
        else:
            #  Retoma o processo
            self.pauseEvent.set()
            self.btnPause.configure(text="PARAR", bg="#f84141")


# ===================== MAIN =====================

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()