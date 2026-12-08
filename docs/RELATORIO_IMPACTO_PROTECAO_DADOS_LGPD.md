# RELATÓRIO DE IMPACTO À PROTEÇÃO DE DADOS PESSOAIS (RIPD / DPIA)
## Sistema Ponto-Facial — Tratamento de Dados Biométricos Sensíveis
### Em conformidade com a Lei Federal nº 13.709/2018 (LGPD) e Portaria MTP nº 671/2021

- **Data do Relatório:** 10 de Novembro de 2026
- **Controlador dos Dados:** Empresas empregadoras contratantes da plataforma Ponto-Facial
- **Operador dos Dados:** PONTO FACIAL TECNOLOGIA LTDA
- **Encarregado pelo Tratamento de Dados Pessoais (DPO):** dpo@pontofacial.com.br
- **Natureza do Tratamento:** Coleta, extração de características biométricas, autenticação facial, armazenamento de vetores matemáticos e registro de jornada de trabalho.

---

## 1. CONTEXTO E FINALIDADE DO TRATAMENTO

### 1.1. Descrição do Fluxo de Dados
O sistema **Ponto-Facial** realiza o controle e registro eletrônico de ponto de colaboradores corporativos por meio de biometria facial. O tratamento de dados envolve:
1. **Cadastro Biométrico (Enrollment):** Captura de foto frontal de referência do colaborador, avaliação de nitidez/qualidade e extração de um vetor latente numérico (embedding) de **512 dimensões** via modelo **ArcFace**. A foto original não precisa ser mantida em banco relacional aberto.
2. **Marcação de Ponto Diária (Verification):** O trabalhador posiciona o rosto em frente à câmera do aplicativo PWA ou totem quiosque. O quadro de vídeo é transmitido via canal cifrado HTTPS/TLS 1.3 para o microsserviço biométrico no servidor.
3. **Detecção de Vivacidade (Liveness / Anti-Spoofing):** O módulo **MiniFASNet** analisa a imagem em busca de artefatos de ataque de apresentação (ex: foto estática, tela de celular, máscara).
4. **Comparação Geométrica:** O vetor extraído do frame atual é comparado contra o vetor cadastrado por meio de similaridade de cosseno. Se o índice for igual ou superior a 0.82, a identidade é confirmada e o ponto registrado com carimbo de tempo NTP e assinatura digital.

---

## 2. BASES LEGAIS DO TRATAMENTO (LGPD ART. 11)

Como a biometria facial constitui **Dado Pessoal Sensível (Art. 5º, inciso II)**, o tratamento é fundamentado estritamente nas seguintes hipóteses legais previstas no **Artigo 11, inciso II**:

1. **Alínea 'g' — Prevenção à Fraude e à Segurança do Titular:**
   - O uso da biometria facial com validação de vivacidade (*liveness*) impede fraudes trabalhistas graves, tais como o registro de jornada por terceiros não autorizados ("bater ponto pelo colega"), garantindo a autenticidade e a integridade da identidade do trabalhador.
2. **Alínea 'a' — Cumprimento de Obrigação Legal ou Regulatória pelo Controlador:**
   - Atendimento obrigatório ao Artigo 74, § 2º da CLT e aos artigos 75 a 84 da Portaria MTP/MTE nº 671/2021, que impõem ao empregador a obrigatoriedade de registrar a jornada de trabalho com mecanismos fidedignos e invioláveis.

---

## 3. PRINCÍPIOS DA LGPD APLICADOS AO PROJETO

| Princípio da LGPD (Art. 6º) | Medida Implementada no Sistema Ponto-Facial |
| :--- | :--- |
| **Finalidade e Adequação** | Os dados biométricos são coletados exclusivamente para verificação de identidade no momento da marcação de ponto, sendo vedado qualquer uso secundário ou comercial. |
| **Necessidade (Minimização)** | Não são armazenadas fotos faciais completas desprotegidas no banco principal. O sistema armazena prioritariamente o template matemático abstrato (vetor de 512 números decimais), a partir do qual é matematicamente impossível reconstruir o rosto original da pessoa (*one-way mathematical representation*). |
| **Segurança e Confidencialidade** | Criptografia em trânsito (HTTPS / TLS 1.3) e em repouso (AES-256 com chaves gerenciadas via Google Cloud KMS / Secret Manager). |
| **Transparência e Livre Acesso** | Termo de ciência e consentimento prévio exibido no primeiro acesso do colaborador, com acesso instantâneo aos comprovantes e relatórios de espelho de ponto. |
| **Não Discriminação** | Modelos de detecção e extração de características (SCRFD e ArcFace) treinados em bases de dados globais com ampla variabilidade demográfica e tonalidades de pele, minimizando vieses algorítmicos. |

---

## 4. ANÁLISE DE RISCOS E MEDIDAS DE SALVAGUARDA

### Risco 1: Ataque de Apresentação (Foto ou Vídeo de Terceiro)
- **Gravidade:** Alta | **Probabilidade:** Média
- **Medida de Mitigação:** Implementação do módulo nativo **MiniFASNet (Anti-Spoofing)** no microsserviço UniFace. Imagens sem textura de pele real, reflexos de tela ou profundidade anatômica são imediatamente reprovadas com o código `presentation_attack_detected`.

### Risco 2: Violação de Confidencialidade / Acesso Indevido a Dados Biométricos
- **Gravidade:** Crítica | **Probabilidade:** Baixa
- **Medida de Mitigação:**
  - Isolamento de regras do Cloud Firestore (`firestore.rules`): clientes comuns não podem ler dados biométricos de terceiros.
  - O microsserviço de biometria opera no Google Cloud Run em rede VPC privada, comunicando-se exclusivamente com as Cloud Functions autenticadas via Service Account e chave `X-Biometric-Api-Key`.

### Risco 3: Alteração ou Manipulação Histórica de Marcações
- **Gravidade:** Crítica | **Probabilidade:** Baixa
- **Medida de Mitigação:** Registros de ponto na coleção `timeRecords` são declarados **imutáveis** nas regras de banco de dados (`allow update, delete: if false`). Cada registro recebe o hash criptográfico **SHA-256** derivado no momento da gravação e carimbo de tempo oficial NTP.

---

## 5. POLÍTICA DE RETENÇÃO E DESCARTE DE DADOS

1. **Templates Biométricos (Embeddings):** Mantidos durante toda a vigência do contrato de trabalho do colaborador com a empresa empregadora.
2. **Rescisão Contratual:** O template biométrico é excluído permanentemente do sistema em até 30 dias após o desligamento do funcionário.
3. **Registros Fiscais de Ponto (TimeRecords e Arquivos AFD/AEJ):** Preservados pelo prazo prescricional legal de 5 anos (Art. 7º, XXIX da Constituição Federal e Art. 11 da CLT) para fins de fiscalização trabalhista e previdenciária.

---

## 6. CONCLUSÃO DO ENCARREGADO DE DADOS (DPO)

O tratamento de dados biométricos implementado no sistema **Ponto-Facial** cumpre integralmente os requisitos da Lei Geral de Proteção de Dados (LGPD). A transição da inferência client-side para o microsserviço **UniFace** no servidor elimina as vulnerabilidades de manipulação local e assegura um padrão de segurança da informação compatível com as melhores práticas internacionais da ISO/IEC 30107 e ISO/IEC 27001.

São Paulo, 10 de Novembro de 2026.

___________________________________________________________  
**Encarregado pelo Tratamento de Dados Pessoais (DPO)**  
PONTO FACIAL TECNOLOGIA LTDA
