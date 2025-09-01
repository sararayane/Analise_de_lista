#Bibliotecas usadas no programa 
from pathlib import Path
import unicodedata
import pandas as pd
import re
import nltk
from nltk.corpus import stopwords as nltk_stop
from nltk.tokenize import word_tokenize
from wordcloud import STOPWORDS

#Onde vai armazenar os resultados 
SAIDA = Path("outputs")                     
SAIDA.mkdir(exist_ok=True)

#Minhas duvidas principais 
MINHAS_DUVIDAS = ['ibm', 'barramento', 'escalonamento', 'pipeline']
#top 10 palavras para o grafico de barras 
TOP_N = 10    

#Função usadas para remoção de espações e acentos nas palavras 
def normalizacao_texto(texto: str) -> str:
    if texto is None:
        return ""
    texto = str(texto).strip().lower()
    texto = "".join(ch for ch in unicodedata.normalize("NFD", texto) if unicodedata.category(ch) != "Mn")
    return " ".join(texto.split())

#Função usada para achar os dados no execel
def localizar_arquivo() -> Path:
    pasta = Path("data")
    for candidato in (pasta / "Página1.xlsx", pasta / "Pagina1.xlsx"):
        if candidato.exists():
            return candidato
    arquivos_xlsx = sorted(pasta.glob("*.xlsx"))
    if arquivos_xlsx:
        return arquivos_xlsx[0]
    raise FileNotFoundError("Nenhum .xlsx encontrado na pasta do script.")

#Função usada para carregar a planilha
def carregar_planilha(caminho: Path) -> pd.DataFrame:
    if caminho.suffix.lower() != ".xlsx":
        raise ValueError("Use um arquivo .xlsx válido.")
    try:
        return pd.read_excel(caminho, engine="openpyxl")
    except ImportError:
        raise ImportError("Instale o openpyxl: pip install openpyxl")
    except Exception:
        print("Aviso: falha ao abrir como .xlsx; tentando como CSV renomeado...")
        return pd.read_csv(caminho, sep=None, engine="python", encoding="utf-8")

#Função usada para achar automaticamente a coluna conceito e resposta 
def identificar_colunas(planilha: pd.DataFrame) -> tuple[str, str]:
    mapa_normalizado = {normalizacao_texto(c): c for c in planilha.columns}
    candidatos_conceito = [normalizacao_texto(x) for x in ["conceito", "conceitos", "palavra", "termo", "tema"]]
    candidatos_resposta = [normalizacao_texto(x) for x in [
        "primeira coisa que tem vem a cabeca",
        "primeira coisa que te vem a cabeca",
        "primeira coisa que vem a cabeca",
        "resposta",
        "associacao",
        "associação",
    ]]
    coluna_conceito = coluna_resposta = None
    for normalizado, real in mapa_normalizado.items():
        if coluna_conceito is None and any(k in normalizado for k in candidatos_conceito):
            coluna_conceito = real
        if coluna_resposta is None and any(k in normalizado for k in candidatos_resposta):
            coluna_resposta = real
    if not coluna_conceito:
        raise KeyError(f"Coluna de 'Conceito' não encontrada. Cabeçalhos: {list(planilha.columns)}")
    if not coluna_resposta:
        raise KeyError(f"Coluna de 'Resposta' não encontrada. Cabeçalhos: {list(planilha.columns)}")
    return coluna_conceito, coluna_resposta

#Função para realizar o stopwords e tokenizar 
def garantir_nltk():
    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt", quiet=True)
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords", quiet=True)

#Função para eliminar as palavras que mais podem poluir 
def construir_stopwords() -> set:
    garantir_nltk()
    portugues = set(nltk_stop.words("portuguese"))
    extras = {
        "de","da","do","das","dos","e","a","o","os","as","um","uma","que","para","por","com",
        "em","no","na","nos","nas","ao","aos","se","sem","sobre","entre","mais","menos",
        "muito","pouco","seja","usado","outro","ideia","todo","ele","primeira","pelo","pode",
        "qual","feito","essa","nada","sei","alguma","fazer","vem","ate","cada","conheco","ma","algo",
        "varios","baseado","parte"
    }
    return STOPWORDS.union(portugues).union(extras)

#função para remover os stopwords, pontuações e numeros isolados
def tokenizacao_limpa(texto: str, sw: set) -> list:
    tokens = word_tokenize(texto, language="portuguese")
    lista_saida = []
    for t in tokens:
        t = normalizacao_texto(t)
        if not t or t in sw:
            continue
        if not re.fullmatch(r"[a-z0-9]+", t):
            continue
        if len(t) <= 1:
            continue
        lista_saida.append(t)
    return lista_saida