// packages/core-legal/src/receipt671.ts
import { createHash } from 'crypto';

export interface ComprovantePontoDados {
  razaoSocial: string;
  cnpjEmpregador: string;
  cnoOuCaepf?: string;
  nomeTrabalhador: string;
  cpfTrabalhador: string;
  dataHoraISO: string;       // Formato ISO: AAAA-MM-DDTHH:MM:SSZ
  dataHoraFormatada: string; // Ex: 10/11/2026 08:00:15 (Horário de Brasília)
  nsr: number;
  inpiRegistro: string;      // Registro oficial do REP-P no INPI (Art. 75)
  repNome: string;           // Nome oficial do software REP-P
  tipoMarcação: 'entrada' | 'saida' | 'intervalo_inicio' | 'intervalo_fim';
  geolocalizacao?: {
    latitude: number;
    longitude: number;
  };
}

export interface ComprovantePontoGerado {
  hashSha256: string;
  dadosFormatados: ComprovantePontoDados;
  textoLegivel: string;
}

function normalizarCpfCnpj(valor: string): string {
  return (valor || '').replace(/\D+/g, '');
}

/**
 * Gera o hash de integridade e o texto padronizado do Comprovante de Registro de Ponto do Trabalhador
 * em estrita conformidade com os artigos 79 e 80 da Portaria MTP/MTE nº 671/2021.
 */
export function gerarComprovantePonto(dados: ComprovantePontoDados): ComprovantePontoGerado {
  const cnpjLimpo = normalizarCpfCnpj(dados.cnpjEmpregador);
  const cpfLimpo = normalizarCpfCnpj(dados.cpfTrabalhador);

  const payloadCanonico = [
    `EMPREGADOR:${cnpjLimpo}`,
    `RAZAO:${dados.razaoSocial.trim()}`,
    `TRABALHADOR_CPF:${cpfLimpo}`,
    `TRABALHADOR_NOME:${dados.nomeTrabalhador.trim()}`,
    `DATA_HORA:${dados.dataHoraISO}`,
    `NSR:${dados.nsr}`,
    `REP_INPI:${dados.inpiRegistro.trim()}`,
    `TIPO:${dados.tipoMarcação}`
  ].join('|');

  const hashSha256 = createHash('sha256').update(payloadCanonico, 'utf8').digest('hex').toUpperCase();

  const textoLegivel = [
    '====================================================================',
    '       COMPROVANTE DE REGISTRO DE PONTO DO TRABALHADOR',
    '        (Conforme Art. 79 e 80 da Portaria MTP nº 671/2021)',
    '====================================================================',
    `Empregador:      ${dados.razaoSocial}`,
    `CNPJ/CAEPF:      ${dados.cnpjEmpregador}`,
    `Trabalhador:     ${dados.nomeTrabalhador}`,
    `CPF:             ***.${cpfLimpo.slice(3, 6)}.${cpfLimpo.slice(6, 9)}-**`,
    `Data e Horário:  ${dados.dataHoraFormatada}`,
    `NSR:             ${dados.nsr.toString().padStart(9, '0')}`,
    `Programa REP-P:  ${dados.repNome} (Registro INPI: ${dados.inpiRegistro})`,
    `Tipo de Marcação:${dados.tipoMarcação.toUpperCase()}`,
    '--------------------------------------------------------------------',
    `Código de Integridade (SHA-256):`,
    hashSha256,
    '===================================================================='
  ].join('\n');

  return {
    hashSha256,
    dadosFormatados: {
      ...dados,
      cnpjEmpregador: cnpjLimpo,
      cpfTrabalhador: cpfLimpo
    },
    textoLegivel
  };
}
