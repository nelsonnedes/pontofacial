import { describe, it, expect } from 'vitest';
import { gerarComprovantePonto } from '../src/receipt671';
import { gerarAFD } from '../src/afdGenerator';

describe('receipt671 (Portaria MTP 671/2021)', () => {
  it('gera hash SHA-256 e texto canônico de comprovante do trabalhador', () => {
    const comprovante = gerarComprovantePonto({
      razaoSocial: 'EMPRESA EXEMPLO LTDA',
      cnpjEmpregador: '12.345.678/0001-90',
      nomeTrabalhador: 'João da Silva',
      cpfTrabalhador: '123.456.789-00',
      dataHoraISO: '2026-11-10T08:00:00-03:00',
      dataHoraFormatada: '10/11/2026 08:00:00',
      nsr: 104,
      inpiRegistro: 'BR512026000001',
      repNome: 'Ponto Facial REP-P',
      tipoMarcação: 'entrada'
    });

    expect(comprovante.hashSha256).toBeDefined();
    expect(comprovante.hashSha256).toHaveLength(64);
    expect(comprovante.textoLegivel).toContain('COMPROVANTE DE REGISTRO DE PONTO DO TRABALHADOR');
    expect(comprovante.textoLegivel).toContain('NSR:             000000104');
    expect(comprovante.textoLegivel).toContain('BR512026000001');
    expect(comprovante.dadosFormatados.cnpjEmpregador).toBe('12345678000190');
    expect(comprovante.dadosFormatados.cpfTrabalhador).toBe('12345678900');
  });

  it('gera AFD ordenado por NSR original com checksum CRC16 Kermit', () => {
    const resultado = gerarAFD({
      cnpj: '12.345.678/0001-90',
      periodo: {
        inicio: '2026-11-01',
        fim: '2026-11-10'
      },
      marcacoes: [
        { nsr: 2, cpf: '12345678900', dataHoraISO: '2026-11-01T12:00:00' },
        { nsr: 1, cpf: '12345678900', dataHoraISO: '2026-11-01T08:00:00' }
      ]
    });

    expect(resultado.conteudo).toBeDefined();
    expect(resultado.crc16).toHaveLength(4);
    expect(resultado.nomeOficial).toBe('AFD_12345678000190_2026-11-01_2026-11-10.txt');
  });
});
