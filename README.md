# ✈️ Monitor Automatizado de Passagens Aéreas (`THE -> RIO`)

Bot em **Python** integrado ao **GitHub Actions** para monitoramento contínuo de tarifas aéreas no Google Voos, com envio automático de alertas por e-mail via **SMTP (Gmail)** sempre que uma passagem atinge a meta de orçamento definida.

---

## 🎯 Objetivo do Projeto

Tarifas aéreas domésticas em períodos de alta temporada sofrem oscilações bruscas ao longo do dia — com quedas pontuais ocorrendo frequentemente durante a madrugada. Este projeto automatiza a varredura de preços entre **Teresina (THE)** e **Rio de Janeiro (GIG / SDU)** em uma janela específica de datas, eliminando a necessidade de checagem manual e executando 100% na nuvem sem depender de hardware local ligado.

---

## ⚙️ Arquitetura e Tecnologias

* **Linguagem:** Python 3.11
* **Coleta de Dados:** [`fast-flights`](https://pypi.org/project/fast-flights/) (consulta estruturada de voos e tarifas do Google Voos)
* **Notificações:** `smtplib` & `email.mime` (biblioteca padrão do Python conectada via SSL ao servidor SMTP do Gmail)
* **Orquestração e Agendamento:** GitHub Actions (`cron: '0 */2 * * *'`, executando a cada 2 horas, 24/7, além de suporte a disparo manual via `workflow_dispatch`)
* **Segurança:** Gerenciamento de credenciais via *GitHub Encrypted Secrets* e variáveis de ambiente (`os.getenv`), sem exposição de dados sensíveis no código-fonte.

---

## 📂 Estrutura do Repositório

```text
monitor-voo/
├── .github/
│   └── workflows/
│       └── checar_voos.yml   # Pipeline de CI/CD e agendamento (cron a cada 2h)
├── monitor_voo.py            # Script principal de varredura, filtragem e alerta SMTP
└── README.md                 # Documentação do projeto
```

---

## 🔧 Como Configurar e Executar

### 1. Pré-requisitos
* Conta no GitHub (para execução agendada via GitHub Actions) ou Python 3.11+ instalado localmente.
* Conta Gmail com **Verificação em Duas Etapas** ativa e uma **Senha de App** gerada nas configurações de segurança do Google.

### 2. Execução na Nuvem (GitHub Actions)
1. Faça um fork ou clone deste repositório.
2. Acesse **Settings → Secrets and variables → Actions** no seu repositório e cadastre dois *Repository Secrets*:
   * `GMAIL_USUARIO`: endereço de e-mail remetente/destinatário (`seu.email@gmail.com`).
   * `GMAIL_SENHA_APP`: senha de aplicativo de 16 caracteres gerada pelo Google.
3. Na aba **Actions**, habilite os workflows e clique em **Run workflow** para executar a primeira varredura imediatamente.

### 3. Execução Local (Opcional)
```bash
# Clonar o repositório
git clone [https://github.com/M3ri3/monitor-voo.git](https://github.com/M3ri3/monitor-voo.git)
cd monitor-voo

# Instalar a dependência
pip install fast-flights

# Definir variáveis de ambiente e executar
export GMAIL_USUARIO="seu.email@gmail.com"
export GMAIL_SENHA_APP="sua_senha_de_app"
python monitor_voo.py
```

---

## 🎛️ Parâmetros Configuráveis (`monitor_voo.py`)

| Parâmetro | Descrição | Valor Padrão |
| :--- | :--- | :--- |
| `ORIGEM` | Código IATA do aeroporto de partida | `"THE"` |
| `DESTINO` | Código IATA ou cidade de destino (`RIO` busca `GIG` e `SDU`) | `"RIO"` |
| `PRECO_IDEAL` | Meta principal para destaque como super oferta | `700.0` (R$) |
| `PRECO_TETO` | Valor máximo aceito para disparo de alerta | `850.0` (R$) |
| `DATA_INICIO` | Primeiro dia da janela de busca | `date(2027, 1, 2)` |
| `DATA_FIM` | Último dia da janela de busca | `date(2027, 1, 12)` |
| `MODO_TESTE_EMAIL` | Envia e-mail de diagnóstico a cada execução quando `True` | `False` |

---

## 📌 Observação sobre Uso

Este projeto foi desenvolvido para fins de automação pessoal e estudo de pipelines agendados com GitHub Actions, utilizando intervalos moderados de requisição (`time.sleep`) e frequência espaçada a cada 2 horas.
