# 🤖 BotEasyInventory — Automação de Exclusão de Equipamentos

Automação desenvolvida em Python com Selenium para exclusão em massa de equipamentos no sistema **Easy Inventory**, com interface gráfica intuitiva e geração de relatórios em `.txt`.

---

## 📋 Funcionalidades

- Login automático no sistema Easy Inventory
- Leitura de tombamentos a partir de planilha `.xlsx`
- Exclusão automática de equipamentos em sequência
- Pausa e retomada do processo durante a execução
- Relatório final com equipamentos excluídos e não encontrados
- Geração automática de log `.txt` ao final de cada execução
- Interface gráfica com acompanhamento em tempo real

---

## 🖥️ Pré-requisitos

### Para usar o executável `.exe`
- **Google Chrome** instalado na máquina
- Pasta com os arquivos:
  ```
  ExclusaoEquipamentos/
  ├── ExclusaoEquipamentos.exe
  ├── tombamentos_modelo.xlsx
  └── logs/
  ```

### Para rodar o código fonte
- Python 3.10+
- Instalar as dependências:

```bash
pip install selenium pandas openpyxl pillow webdriver-manager
```

---

## 🚀 Como usar

### 1. Preencha a planilha
Abra o arquivo `tombamentos_modelo.xlsx` e insira os números de tombamento na coluna `TOMBAMENTO`, um por linha.

### 2. Execute o programa
Clique duas vezes no `ExclusaoEquipamentos.exe` ou rode via terminal:

```bash
python BotEasyInventory.py
```

### 3. Preencha as credenciais
Informe seu **usuário** e **senha** do sistema Easy Inventory.

### 4. Selecione a planilha
Clique no botão 📂 para selecionar a planilha com os tombamentos, ou utilize a planilha padrão da pasta.

### 5. Inicie a automação
Clique em **INICIAR** ou pressione `Enter` para começar o processo.

### 6. Acompanhe os logs
O painel de logs exibe em tempo real o status de cada tombamento processado.

---

## 📁 Estrutura do Projeto

```
BotEasyInventory/
├── BotEasyInventory.py       # Código fonte principal
├── easyLogoPng.png           # Logo da interface
├── icone_logo-easy.ico       # Ícone do executável
├── tombamentos_modelo.xlsx   # Planilha modelo de tombamentos
└── logs/                     # Logs gerados automaticamente
```

---

## 📦 Gerar Executável

Para gerar o `.exe` para distribuição, execute na pasta do projeto:

```bash
pyinstaller --onefile --windowed --name "ExclusaoEquipamentos" --add-data "easyLogoPng.png;." --icon "icone_logo-easy.ico" --hidden-import selenium.webdriver.chrome.webdriver --hidden-import selenium.webdriver.chromium.webdriver --hidden-import selenium.webdriver.remote.webdriver --hidden-import selenium.webdriver.common.service --hidden-import selenium.webdriver.common.driver_finder --hidden-import selenium.webdriver.chrome.service --hidden-import selenium.webdriver.support.expected_conditions --hidden-import selenium.webdriver.support.wait --hidden-import pandas --hidden-import openpyxl --hidden-import PIL --hidden-import PIL.Image --hidden-import PIL.ImageTk --collect-all selenium BotEasyInventory.py
```

O executável será gerado na pasta `dist/`. Copie o `.exe` junto com a planilha e a pasta `logs` para distribuição.

---

## 📄 Logs

Ao final de cada execução, um arquivo `.txt` é gerado automaticamente na pasta `logs/` com o nome `log_YYYYMMDD_HHMMSS.txt`, contendo todo o histórico de operações realizadas.

---

## 🛠️ Tecnologias

- [Python](https://www.python.org/)
- [Selenium](https://www.selenium.dev/)
- [Pandas](https://pandas.pydata.org/)
- [Tkinter](https://docs.python.org/3/library/tkinter.html)
- [OpenPyXL](https://openpyxl.readthedocs.io/)
- [Pillow](https://pillow.readthedocs.io/)
- [PyInstaller](https://pyinstaller.org/)

---

## ⚠️ Observações

- A planilha `tombamentos_modelo.xlsx` deve estar na mesma pasta que o executável
- O Google Chrome deve estar instalado na máquina onde o `.exe` será executado
- Em caso de tombamento não encontrado, o sistema registra no log e segue para o próximo automaticamente
