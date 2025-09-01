
#Cabeçalho do programa 
from pathlib import Path
from .preprocessamento import (
    localizar_arquivo, carregar_planilha, identificar_colunas,
    normalizacao_texto, construir_stopwords, tokenizacao_limpa,
    SAIDA, MINHAS_DUVIDAS, TOP_N
)
from .analise import categoria
from .visualizacao import grafico_barras, grafico_wordcloud, grafico_pizza
from .relatorio import gerar_pdf

def principal():
    #Parte que vai ler o arquivo 
    caminho_arquivo = localizar_arquivo()
    print(f"Lendo arquivo: {caminho_arquivo.name}")
    planilha = carregar_planilha(caminho_arquivo)

    planilha.columns = [str(c).strip() for c in planilha.columns]
    coluna_conceito, coluna_resposta = identificar_colunas(planilha)

    planilha = planilha.dropna(subset=[coluna_conceito, coluna_resposta]).copy()
    planilha["Conceito"] = planilha[coluna_conceito].astype(str).apply(normalizacao_texto)
    planilha["Resposta"] = planilha[coluna_resposta].astype(str).apply(normalizacao_texto)
    planilha = planilha[(planilha["Conceito"] != "") & (planilha["Resposta"] != "")]

    #Parte que analisa a frequencias das palavras enviadas 
    contagem_conceitos = planilha["Conceito"].value_counts()
    print("\nTop conceitos:")
    print(contagem_conceitos.head(TOP_N))

    #Parte que vai analisar a palavra mais frequente 
    top_conceitos = contagem_conceitos.head(TOP_N)
    grafico_barras(top_conceitos, TOP_N)

    #Tokenização + stopwords
    stopwords_total = construir_stopwords()
    tokens_processados = []
    for resposta in planilha["Resposta"]:
        tokens_processados.extend(tokenizacao_limpa(resposta, stopwords_total))
    texto_filtrado = " ".join(tokens_processados)

    #Visualização das palavras 
    grafico_wordcloud(texto_filtrado, stopwords_total)

    #Onde categoriza as palavras 
    planilha["Categoria"] = planilha["Resposta"].apply(categoria)
    contagem_categorias = planilha["Categoria"].value_counts()

    #Grafico de pizza 
    grafico_pizza(contagem_categorias)

    #Comparação com minhas dúvidas 
    minhas_normalizadas = [normalizacao_texto(x) for x in MINHAS_DUVIDAS]
    presentes = [d for d in minhas_normalizadas if d in set(contagem_conceitos.index)]
    total_encontrados = len(presentes)

    #Relatório pedido feito em Markdown
    top_str = contagem_conceitos.head(TOP_N).to_string()
    cat_str = contagem_categorias.to_string() if not contagem_categorias.empty else "— sem dados —"
    presentes_str = ", ".join(presentes) if presentes else "—"

    relatorio = (
        "#Analise do arquivo\n\n"
        f"**Arquivo analisado:** {caminho_arquivo.name}  \n"
        f"**Total de respostas analisadas:** {len(planilha)}\n\n"
        "## Metodologia usada no programa\n"
        ".Instalação da biblioteca pandas para leitura e limpeza;\n"
        ".NLTK para tokenização e stopwords em portugues;\n"
        ".Frequência para *conceitos* e  a nuvem para  *palavras* das respostas;\n"
        ".Mostrando as categorias pedidas (Sintaxe, Lógica, Bibliotecas, Erro, Conceito Geral);\n"
        ".Visualização dos graficos pizza e em barras pedido.\n\n"
        f"## Top {min(TOP_N, len(contagem_conceitos))} conceitos mais mandados na planilha\n"
        "```\n"
        f"{top_str}\n"
        "```\n\n"
        "## Visualizações\n"
        "- Top 10 conceitos: `frequencia_e_conceitos_grafico.png`\n"
        "- Distribuição por categoria: `categorias_pizza.png`\n"
        "- WordCloud das respostas: `palavras_mais_frequentes.png`\n\n"
        "## Categorias (contagem)\n"
        "```\n"
        f"{cat_str}\n"
        "```\n\n"
        "## Comparação com minhas dúvidas\n"
        f"Dúvidas pessoais que foram mandadas: {MINHAS_DUVIDAS}  \n"
        f"Presentes entre os conceitos: {presentes_str}  \n"
        f"Encontradas nas respostas: **{total_encontrados}** de **{len(MINHAS_DUVIDAS)}**\n"
    )
    Path(SAIDA / "relatorio.md").write_text(relatorio, encoding="utf-8")

    #Gerar o PDF 
    resumo = (
        f"Arquivo analisado: {caminho_arquivo.name}\n"
        f"Total de respostas analisadas: {len(planilha)}\n\n"
        f"Top {TOP_N} conceitos:\n{contagem_conceitos.head(TOP_N).to_string()}\n\n"
        f"Categorias:\n{contagem_categorias.to_string() if not contagem_categorias.empty else '— sem dados —'}\n\n"
        f"Minhas dúvidas mandadas: {MINHAS_DUVIDAS}\n"
        f"Encontradas no meio das palavras: {total_encontrados} de {len(MINHAS_DUVIDAS)}\n"
    )
    graficos = [
        SAIDA / "frequencia_e_conceitos_grafico.png",
        SAIDA / "categorias_pizza.png",
        SAIDA / "palavras_mais_frequentes.png"
    ]
    gerar_pdf(SAIDA / "relatorio.pdf", resumo, graficos)

    print("\nAnálise finalizada. Arquivos gerados em 'outputs/':")
    print(f" - {SAIDA / 'frequencia_e_conceitos_grafico.png'}")
    print(f" - {SAIDA / 'categorias_pizza.png'}")
    print(f" - {SAIDA / 'palavras_mais_frequentes.png'}")
    print(f" - {SAIDA / 'relatorio.md'}")
    print(f" - {SAIDA / 'relatorio.pdf'}")

#Executar o programa 
if __name__ == "__main__":
    principal()