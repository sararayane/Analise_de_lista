#PDF como arquivo extra alem do relatorio.md
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from pathlib import Path
from .preprocessamento import SAIDA, MINHAS_DUVIDAS, TOP_N

#Função para gerar o arquivo PDF pedido 
def gerar_pdf(caminho_pdf: Path, resumo: str, graficos: list):
    c = canvas.Canvas(str(caminho_pdf), pagesize=A4)
    largura, altura = A4
    c.setFont("Helvetica-Bold", 14)
    c.drawString(2*cm, altura - 2*cm, "Relatorio da Analise")
    c.setFont("Helvetica", 10)
    y = altura - 3*cm
    for linha in resumo.split("\n"):
        c.drawString(2*cm, y, linha)
        y -= 0.5*cm
    for grafico in graficos:
        if y < 10*cm:
            c.showPage()
            y = altura - 2*cm
        c.drawImage(str(grafico), 2*cm, y-8*cm, width=14*cm, height=8*cm)
        y -= 9*cm
    c.save()