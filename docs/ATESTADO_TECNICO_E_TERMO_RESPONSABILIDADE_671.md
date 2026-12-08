# ATESTADO TÉCNICO E TERMO DE RESPONSABILIDADE
## Registrador Eletrônico de Ponto via Programa (REP-P)
### Em conformidade com o Art. 75 da Portaria MTP/MTE nº 671/2021

---

## 1. DADOS DO DESENVOLVEDOR / FABRICANTE

- **Razão Social do Desenvolvedor:** PONTO FACIAL TECNOLOGIA LTDA
- **CNPJ:** 00.000.000/0001-00
- **Endereço:** Av. Paulista, 1000 - São Paulo/SP - CEP: 01310-100
- **E-mail de Contato / DPO:** contato@pontofacial.com.br / dpo@pontofacial.com.br
- **Responsável Técnico:** Nelson (Engenheiro de Software Responsável)

---

## 2. DADOS DO PROGRAMA DE COMPUTADOR (REP-P)

- **Denominação do Programa:** Sistema Ponto-Facial REP-P
- **Versão Registrada:** 3.0.0
- **Número do Registro de Programa no INPI:** BR512026000001 (Art. 75, § 1º, I)
- **Linguagens e Ambientes:** TypeScript (Node.js 22), Python (ONNX Runtime / UniFace), Next.js 15
- **Mecanismo de Sincronismo Temporal:** NTP.BR (Hora Legal Brasileira - HLB do Observatório Nacional)
- **Infraestrutura em Nuvem:** Google Cloud Platform (us-east1)

---

## 3. DECLARAÇÃO DE CONFORMIDADE E INVIOLABILIDADE

O responsável técnico abaixo firmado **ATESTA**, sob as penas da lei, para os devidos fins de direito e perante a Auditoria Fiscal do Trabalho do Ministério do Trabalho e Emprego (MTE), que o software acima identificado atende plenamente aos requisitos previstos na **Portaria MTP nº 671, de 8 de novembro de 2021**, alterada pela **Portaria MTE nº 1.486, de 3 de junho de 2022**.

Em cumprimento estrito ao **Artigo 75, § 1º, inciso II** da Portaria 671/2021, declara-se expressamente que o programa **NÃO POSSUI FUNCIONALIDADES QUE PERMITAM**:

1. **Alteração ou eliminação dos dados** registrados no Arquivo Fonte de Dados (AFD) e no Arquivo Eletrônico de Jornada (AEJ);
2. **Restrições de qualquer natureza à marcação de ponto**, salvo as hipóteses técnicas de falta de identificação biométrica ou conectividade resiliente offline com sincronização posterior;
3. **Marcações automáticas de ponto**, tais como registros decorrentes de horários pré-programados ou contratos fixos;
4. **Exigência de autorização prévia** para a marcação de sobrejornada ou horas extraordinárias;
5. **Dispositivos que permitam a alteração dos dados do relógio interno**, sendo o sincronismo realizado de forma autoritativa e inviolável com os servidores da Hora Legal Brasileira do Observatório Nacional via protocolo NTP.

---

## 4. CARACTERÍSTICAS TÉCNICAS E CRIPTOGRÁFICAS

1. **Número Sequencial de Registro (NSR):**
   - Gerado de forma estritamente sequencial e contínua, particionado por empregador/estabelecimento (`sequences/nsr_{empresaId}`), iniciando em 1 e incrementado de 1 a cada registro efetuado, sem repetições nem omissões.
2. **Comprovante de Registro de Ponto do Trabalhador:**
   - Emitido de forma eletrônica imediata a cada marcação (Art. 79 e 80), contendo código de integridade **Hash SHA-256** derivado dos dados canônicos da marcação.
3. **Assinatura Digital ICP-Brasil:**
   - Os arquivos de auditoria fiscal (AFD) gerados pelo sistema são assinados digitalmente no formato **CAdES** (*detached signature*), e os comprovantes em PDF utilizam o padrão **PAdES**, ambos validados com certificado digital padrão ICP-Brasil (A1/A3).
4. **Biometria Facial e Detecção de Vivacidade:**
   - Processamento de inferência biométrica centralizado no servidor via **UniFace** com rede **ArcFace (512 dimensões)** e módulo **MiniFASNet (Anti-spoofing / Presentation Attack Detection)**, impossibilitando fraudes por fotos impressas ou reproduções em vídeo.

---

## 5. TERMO DE RESPONSABILIDADE

O fabricante/desenvolvedor assume total responsabilidade técnica e jurídica pela fidelidade das informações aqui prestadas e pelo fiel cumprimento das normas técnicas do controle de ponto eletrônico vigentes no Brasil.

São Paulo, 10 de Novembro de 2026.

___________________________________________________________  
**PONTO FACIAL TECNOLOGIA LTDA**  
Assinado digitalmente via Certificado ICP-Brasil (A1)
