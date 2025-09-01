#Bibliotecas de gráficos
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

from .preprocessamento import SAIDA

def grafico_barras(top_conceitos, TOP_N):
    plt.figure(figsize=(10, 5))
    sns.barplot(x=top_conceitos.values, y=top_conceitos.index, palette="viridis")
    plt.title(f"Top {TOP_N} Conceitos Mais Frequentes")
    plt.xlabel("Frequência")
    plt.ylabel("Conceito")
    plt.tight_layout()
    plt.savefig(SAIDA / "frequencia_e_conceitos_grafico.png")
    plt.close()

def grafico_wordcloud(texto_filtrado, stopwords_total):
    if texto_filtrado:
        nuvem = WordCloud(width=1200, height=600, background_color="white",
                          stopwords=stopwords_total, collocations=False).generate(texto_filtrado)
        plt.figure(figsize=(12, 6))
        plt.imshow(nuvem, interpolation="bilinear")
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(SAIDA / "palavras_mais_frequentes.png")
        plt.close()
    else:
        print("Aviso: sem tokens para gerar a wordcloud.")

def grafico_pizza(contagem_categorias):
    if not contagem_categorias.empty:
        plt.figure(figsize=(7.5, 7.5))
        fatias, _ = plt.pie(
            contagem_categorias.values,
            labels=None,
            startangle=90,
            counterclock=False
        )
        plt.title("Distribuição de Dúvidas por Categoria")

        porcentagens = contagem_categorias.values / contagem_categorias.values.sum() * 100
        labels_legenda = [f"{cat} ({p:.1f}%)" for cat, p in zip(contagem_categorias.index, porcentagens)]

        plt.legend(
            fatias,
            labels_legenda,
            title="Categorias",
            loc="lower center",
            bbox_to_anchor=(0.5, -0.08),
            ncol=min(3, len(contagem_categorias.index))
        )
        plt.tight_layout()
        plt.savefig(SAIDA / "categorias_pizza.png", bbox_inches="tight")
        plt.close()
    else:
        print("Aviso: nenhuma categoria atribuída.")