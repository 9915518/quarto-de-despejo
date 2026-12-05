"""Textos narrativos do jogo (originais, escritos para o jogo).

Os cinco episódios foram escolhidos a partir de fatos documentados sobre
"Quarto de Despejo". Nenhum texto reproduz páginas do livro; as páginas do
jogo são resumos curtos. Onde o dia exato de uma anotação não foi confirmado,
o jogo mostra apenas o período (por exemplo "1958"), sem inventar datas.
"""

LEVELS = [
    {
        "day": "DIA 1",
        "name": "O CANINDÉ",
        "date": "15 de julho de 1955",
        "page_title": "15 de julho de 1955",
        "page": [
            "O diário que o país conheceria começa neste dia. Era o aniversário "
            "de Vera Eunice, filha de Carolina, e ela queria lhe dar um par de "
            "sapatos. Mas o preço dos alimentos tornava o presente impossível.",
            "No fim, Carolina achou um par no lixo, lavou, remendou e deu à "
            "menina. Era assim a vida no Canindé, favela às margens do rio "
            "Tietê, em São Paulo: ela catava papel para sustentar os filhos e "
            "anotava o que via em cadernos.",
        ],
        "end": "A sacola está pesada. Em casa, Vera Eunice espera, e há "
               "sapatos lavados e remendados para o aniversário.",
    },
    {
        "day": "DIA 2",
        "name": "A FOME",
        "date": "13 de maio de 1958",
        "page_title": "13 de maio de 1958",
        "page": [
            "Em 13 de maio, o Brasil lembrava a Abolição, data em que a "
            "escravidão foi oficialmente encerrada, em 1888. Para Carolina, "
            "aquele dia tinha outro sentido: ela escreveu que lutava contra a "
            "escravatura atual, a fome.",
            "Alimentar três filhos exigia horas de caminhada atrás de papel e "
            "outros materiais para vender. O diário mostra que a comida era "
            "uma preocupação de quase todos os dias, e escrever era uma forma "
            "de não deixar esse peso sem registro.",
        ],
        "end": "Naquele dia, Carolina registrou a fome como a escravidão do "
               "presente. O almoço dependia do que a sacola rendesse.",
    },
    {
        "day": "DIA 3",
        "name": "DESIGUALDADE",
        "date": "Anos do diário, 1958 a 1960",
        "page_title": "Do diário · 1958 a 1960",
        "page": [
            "Carolina descreveu São Paulo como uma casa: o Palácio seria a "
            "sala de visitas, a Prefeitura a sala de jantar, a cidade o "
            "jardim. E a favela? O quintal, onde se joga o lixo.",
            "É dessa imagem que vem o título do livro. Quarto de despejo é o "
            "cômodo onde se guarda o que ninguém quer ver, e era assim que "
            "ela enxergava o lugar reservado aos pobres na cidade que crescia "
            "ao redor.",
        ],
        "end": "Daqui, a cidade parece longe, embora esteja logo ali, do "
               "outro lado do rio e dos trilhos.",
    },
    {
        "day": "DIA 4",
        "name": "CONFLITOS DO COTIDIANO",
        "date": "Do diário, 1958",
        "page_title": "Do diário · 1958",
        "page": [
            "Viver tão perto uns dos outros, com tão pouco, rendia atritos. O "
            "diário anota discussões entre vizinhos, desconfianças e brigas "
            "por motivos pequenos, e mostra a favela como uma comunidade "
            "complexa, não como um cenário.",
            "Carolina não ficava calada. Em 1958, ao ver adultos maltratando "
            "crianças em um parque infantil do Canindé, ela gritou que "
            "poria o nome de todos no livro dela. A escrita também era uma "
            "forma de enfrentar.",
        ],
        "end": "O vento levou os papéis, mas as palavras ficaram nos cadernos.",
    },
    {
        "day": "DIA 5",
        "name": "A ESCRITA",
        "date": "De 1958 a 1960",
        "page_title": "De 1958 a 1960",
        "page": [
            "O jornalista Audálio Dantas, que cobria aquele parque, ouviu a "
            "ameaça, conheceu Carolina e leu seus cadernos. Percebeu que ali "
            "havia uma história que ninguém poderia contar por ela.",
            "Trechos saíram na imprensa e, em agosto de 1960, nasceu o livro "
            "Quarto de Despejo. A primeira edição, de dez mil exemplares, "
            "esgotou em cerca de uma semana. O que era caderno de favela "
            "virou documento do país.",
        ],
        "end": "A escrita já estava feita. Faltava o mundo ler.",
    },
]

ENDING = [
    {
        "title": "A JORNADA",
        "text": [
            "Do Canindé de 1955 aos cadernos de 1960: cinco dias, cinco "
            "páginas, uma mesma voz.",
            "Você acompanhou a fome, a desigualdade, os conflitos e a "
            "decisão de escrever.",
        ],
    },
    {
        "title": "CAROLINA MARIA DE JESUS",
        "text": [
            "Nasceu em Sacramento (MG), em 1914, e morreu em São Paulo, em "
            "1977. Mulher negra, mãe de três filhos e catadora de papel, "
            "escreveu seus diários em cadernos que encontrava no lixo.",
            "Quarto de Despejo saiu em agosto de 1960, vendeu mais de cem "
            "mil exemplares no primeiro ano e foi traduzido para mais de "
            "dez idiomas. Depois vieram Casa de Alvenaria e, postumamente, "
            "Diário de Bitita.",
        ],
    },
    {
        "title": "ESCREVER É REGISTRAR",
        "text": [
            "Carolina escreveu para dizer o que via, e esse registro virou "
            "documento histórico. O diário permanece como testemunho de um "
            "tempo, de um lugar e de uma forma de resistir: contar a própria "
            "história com as próprias palavras.",
        ],
    },
]

CREDITS = ("Projeto escolar inspirado na obra de Carolina Maria de Jesus. "
           "Textos originais baseados em fatos; não reproduzem trechos do livro.")

CONTROLS = [
    ("A / D  ou  SETAS", "andar"),
    ("ESPAÇO", "pular (segure para pular mais alto)"),
    ("ESC", "pausar"),
    ("ENTER / ESPAÇO", "avançar páginas e diálogos"),
    ("M", "ligar / desligar o som"),
    ("F11", "tela cheia"),
]

TIPS = [
    "Pule em cima de um rato para espantá-lo.",
    "Papéis valem 1 moeda e latas valem 2.",
    "Bandeiras guardam seu progresso na fase.",
    "Encontre a página do diário para encerrar o dia.",
]
