#Função para classificar se a palavra é sintaxe, lógica, biblioteca, erro ou conceito geral
from .preprocessamento import normalizacao_texto

def categoria(texto: str) -> str:
    texto_normalizado = " " + normalizacao_texto(texto) + " "
    regras = [
        ("Sintaxe", [
            "sintaxe","indentacao","identacao","identacaoo","parentese","aspas","doispontos","dois pontos",
            "instrucao trap","$job","$load","$run","$end","instrucoes","prompt de comando","shell","in","out"
        ]),
        ("Lógica", [
            "logica","if","else","elif","while","for","condicao","recursao","loop",
            "multiprogramacao","monoprogramacao","timesharing","escalonamento de processadores",
            "paralelismo","chaveamento de contexto","round robin","fila",
            "busca decodificacao execucao","gerenciamento de recursos"
        ]),
        ("Bibliotecas", [
            "pandas","matplotlib","seaborn","nltk","numpy","spacy","wordcloud","openpyxl","pip","import",
            "bibliotecas","dlls","api","api win32","posix","motif","x window system","middleware",
            "drivers","driver de dispositivo","java"
        ]),
        ("Erro", [
            "erro","exception","traceback","typeerror","nameerror","keyerror","valueerror",
            "no module","not found","underflow","bugs","checksum","cache miss","trap","traps",
            "interrupcao","vetor de interrupcao","laco de polling"
        ]),
        ("Conceito Geral", [
            "conceito","pipeline","mutex","thread","processo","ibm","cloud","raid","kernel","multics","futex"
        ])
    ]

    for categoria_nome, chaves in regras:
        for chave in chaves:
            if f" {chave} " in texto_normalizado:
                return categoria_nome
    return "Conceito Geral"