"""Material fictício de demonstração. Cada versão publicada deve ser imutável."""

VERSAO_DIAGNOSTICO = "nivelamento-v1"

# Pares pré/pós na mesma ordem: parte de um total, adição e subtração de frações,
# percentual de um total, desconto, razão percentual e três proporções diretas.
# Cada questão contém tema, enunciado, opções em ordem e índice correto (base zero).
AVALIACOES = {
    "nivelamento-v1": {
        "temas": {
            "fracoes": "Frações",
            "porcentagem": "Porcentagem",
            "proporcionalidade": "Proporcionalidade",
        },
        "pre": (
            ("fracoes", "Uma escola reservou 3/8 de 24 lugares para visitantes. Quantos lugares reservou?",
             ("6 lugares", "8 lugares", "9 lugares", "12 lugares"), 2),
            ("fracoes", "Uma receita usa 2/3 de xícara de farinha e mais 1/6 de xícara. Qual é o total?",
             ("3/9 de xícara", "5/6 de xícara", "1/2 de xícara", "1 xícara"), 1),
            ("fracoes", "Um recipiente tinha 3/4 de litro de água. Foram usados 1/4 de litro. Quanto restou?",
             ("1/2 de litro", "1/4 de litro", "3/4 de litro", "1 litro"), 0),
            ("porcentagem", "Um estoque tem 80 lâmpadas. Se 25% forem utilizadas, quantas lâmpadas serão usadas?",
             ("16 lâmpadas", "25 lâmpadas", "40 lâmpadas", "20 lâmpadas"), 3),
            ("porcentagem", "Uma ferramenta de R$ 150 recebe 10% de desconto. Qual é o preço final?",
             ("R$ 140", "R$ 135", "R$ 15", "R$ 165"), 1),
            ("porcentagem", "Uma turma entregou 18 das 60 fichas previstas. Qual percentual foi entregue?",
             ("18%", "33%", "30%", "42%"), 2),
            ("proporcionalidade", "Três metros de cabo custam R$ 12. No mesmo preço por metro, quanto custam cinco metros?",
             ("R$ 20", "R$ 15", "R$ 24", "R$ 60"), 0),
            ("proporcionalidade", "Em um desenho, 2 cm representam 8 m. Na mesma escala, 7 cm representam quanto?",
             ("14 m", "16 m", "56 m", "28 m"), 3),
            ("proporcionalidade", "Uma máquina produz 6 peças em 15 minutos. No mesmo ritmo, quanto tempo leva para produzir 10 peças?",
             ("19 minutos", "25 minutos", "30 minutos", "36 minutos"), 1),
        ),
        "pos": (
            ("fracoes", "Uma oficina usou 3/5 de um lote de 30 peças. Quantas peças foram usadas?",
             ("15 peças", "18 peças", "10 peças", "20 peças"), 1),
            ("fracoes", "Uma mistura leva 1/4 de litro de um líquido e 3/8 de litro de outro. Qual é o volume total?",
             ("4/12 de litro", "1/8 de litro", "1/2 de litro", "5/8 de litro"), 3),
            ("fracoes", "Um reservatório tinha 7/8 de litro de líquido. Foi retirado 1/2 litro. Quanto restou?",
             ("3/8 de litro", "5/8 de litro", "6/8 de litro", "1/2 litro"), 0),
            ("porcentagem", "Uma biblioteca tem 120 livros para catalogar. Se 25% já foram catalogados, quantos livros são?",
             ("25 livros", "35 livros", "30 livros", "60 livros"), 2),
            ("porcentagem", "Um equipamento de R$ 180 recebe 10% de desconto. Qual é o preço final?",
             ("R$ 170", "R$ 162", "R$ 18", "R$ 198"), 1),
            ("porcentagem", "Em uma oficina de 70 vagas, 28 foram preenchidas. Qual percentual está ocupado?",
             ("40%", "28%", "60%", "42%"), 0),
            ("proporcionalidade", "Quatro quilos de material custam R$ 20. No mesmo preço por quilo, quanto custam sete quilos?",
             ("R$ 27", "R$ 30", "R$ 140", "R$ 35"), 3),
            ("proporcionalidade", "Em uma planta, 3 cm representam 9 m. Na mesma escala, 8 cm representam quanto?",
             ("17 m", "18 m", "24 m", "72 m"), 2),
            ("proporcionalidade", "Uma impressora prepara 8 etiquetas em 12 segundos. No mesmo ritmo, quanto tempo leva para preparar 20 etiquetas?",
             ("30 segundos", "24 segundos", "32 segundos", "40 segundos"), 0),
        ),
    },
}
