# ⚡ api-ecommerce-aws-eb: Deploy Resiliente na AWS Elastic Beanstalk (EB)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-blue?style=for-the-badge&logo=python" alt="Python Version">
  <img src="https://img.shields.io/badge/Framework-Flask-black?style=for-the-badge&logo=flask" alt="Flask Framework">
  <img src="https://img.shields.io/badge/Database-SQLite-white?style=for-the-badge&logo=sqlite" alt="SQLite Database">
  <img src="https://img.shields.io/badge/Cloud-AWS%20EB-F99806?style=for-the-badge&logo=amazon-aws" alt="AWS Elastic Beanstalk">
</p>

### 🎯 Visão Geral do Projeto

Este projeto é uma **API RESTful** desenvolvida em Python (Flask + SQLAlchemy) que implementa os serviços de *backend* essenciais para um E-commerce, como **Registro de Usuários** e Autenticação.

O diferencial e o principal aprendizado deste repositório residem no desafio de **DevOps** e na **superação de falhas críticas de infraestrutura** durante o *deploy* em um ambiente de produção na **AWS Elastic Beanstalk (EB)**.

### 🚧 Os Desafios Superados (E a Prova do Sucesso!)

A implantação em produção expôs problemas de comunicação e inicialização que exigiram uma depuração profunda via SSH e ajustes na arquitetura do código.

| Erro/Desafio | Causa Principal | Solução de Engenharia |
| :--- | :--- | :--- |
| **1. Falha na Comunicação do Servidor (`502 Bad Gateway`)** | Conflito na configuração de inicialização do servidor (Gunicorn) impedindo-o de atender às requisições do Nginx da AWS. | **Simplificação do `Procfile`**: Ajuste do comando Gunicorn para a porta e *entry point* corretos do Flask, garantindo que o servidor web estivesse acessível. |
| **2. Falha de Persistência (`500 Internal Server Error`)** | A API estava no ar, mas falhava ao tentar registrar um usuário porque o arquivo do banco de dados SQLite (`ecommerce.db`) não existia na instância EC2. | **Criação Automática do DB**: Implementação de um *hook* no Flask (`@application.before_request`) para criar o DB e suas tabelas **de forma resiliente** antes da primeira requisição. |
| **3. Dificuldade de Depuração Manual** | Tentativas de criar o DB manualmente via SSH falharam devido à indisponibilidade do comando `flask` no `PATH` do ambiente virtual da AWS (`venv`). | **Conclusão:** A falha provou a necessidade de automatizar a criação do DB via código (solução 2), validando uma arquitetura *cloud-native* que não depende de comandos manuais. |

---

### ✅ Resultado Final

O sucesso foi confirmado com o status de ambiente **`Ok`** no console da AWS e a validação do *endpoint* `/register` via Postman, retornando o status esperado e a mensagem de sucesso.

> 
> **Status: 200 OK** | **Endpoint:** `POST /register` | O usuário foi registrado com sucesso, confirmando que o Gunicorn está ativo e o SQLite está persistindo dados.

### 🛠️ Tecnologias Utilizadas

* **Python 3.12**
* **Flask** (Framework Web)
* **Flask-SQLAlchemy** (ORM para persistência de dados)
* **Gunicorn** (Servidor WSGI)
* **AWS Elastic Beanstalk** (Plataforma de Deploy)

### 🚀 Configuração e Execução Local

Siga os passos abaixo para configurar e executar a API em seu ambiente de desenvolvimento.

1.  **Clone o Repositório:**
    ```bash
    git clone https://github.com/Daniela-guimaraes/api-ecommerce-aws-eb.git
    cd api-ecommerce-aws-eb
    ```

2.  **Crie e Ative o Ambiente Virtual (`venv`):**
    ```bash
    python -m venv venv
    # Linux/macOS
    source venv/bin/activate
    # Windows
    .\venv\Scripts\activate
    ```

3.  **Instale as Dependências:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Inicie a Aplicação:**
    ```bash
    python application.py
    ```

A API estará disponível em `http://127.0.0.1:5000/`.


### 💡 Contribuição e Próximos Passos: O Desafio Continua!

Este projeto é uma prova de que a jornada de *deploy* é cheia de obstáculos, mas cada erro superado nos torna **Devs mais fortes e resilientes**.

Se você identificou alguma otimização de código, conhece uma forma mais elegante de lidar com o contexto de aplicação em *deployments* do Flask na AWS, ou quer implementar uma nova *feature* (como JWT, Swagger ou Integração com RDS):

1.  **Crie uma Issue:** Descreva a melhoria ou *bug* que encontrou.
2.  **Faça um Fork:** Implemente sua solução.
3.  **Abra um Pull Request:** Suas contribuições são muito bem-vindas!

**Qual será o próximo desafio que vamos resolver?** Deixe sua sugestão na aba de Issues! Juntos, transformamos desafios de infraestrutura em aprendizados de alto valor.

---

### 🙌 Agradecimentos e Créditos

O código-fonte inicial e a estrutura básica da API foram desenvolvidos originalmente durante uma imersão **Flask da Rocketseat**.

Este repositório reflete o trabalho de **DevOps e a Engenharia de Resiliência** aplicada para solucionar problemas de *deploy* e persistência de dados em ambiente de produção (AWS Elastic Beanstalk), transformando o projeto base em uma aplicação pronta para o ambiente *cloud*.

Agradeço à Rocketseat pelo conteúdo inicial que serviu como ponto de partida para este aprofundamento técnico.

---
