"""
Gerador de gráficos comparativos para o relatório do Tema 1.
Produz:
  1. Gráfico de barras: tempo médio por método (500 registos)
  2. Gráfico de linhas: escalabilidade (100, 250, 500, 1000 registos)
  3. Diagrama textual da BST (15 nós)
"""

import sys
import os
import random
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

sys.path.insert(0, os.path.dirname(__file__))
from benchmark import construir_sistema, benchmark

# Paleta de cores UNI-Cuanza
CORES = {
    "sequencial": "#C0392B",   # vermelho
    "bst_titulo": "#2980B9",   # azul
    "bst_autor":  "#27AE60",   # verde
    "hash_isbn":  "#8E44AD",   # roxo
}

NOMES = {
    "sequencial": "Sequencial",
    "bst_titulo": "BST (Título)",
    "bst_autor":  "BST (Autor)",
    "hash_isbn":  "Hash (ISBN)",
}

OUTPUT_DIR = "/home/claude/biblioteca_projeto/resultados"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────
#  GRÁFICO 1 — Tempo médio por método (500 registos)
# ─────────────────────────────────────────────────────────────────────

def grafico_barras(tabela: dict, n_livros: int = 500):
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('#F8F9FA')
    ax.set_facecolor('#FFFFFF')

    metodos = list(NOMES.keys())
    medias_us = [tabela[m]["media_ns"] / 1000 for m in metodos]
    cores = [CORES[m] for m in metodos]
    nomes = [NOMES[m] for m in metodos]

    barras = ax.bar(nomes, medias_us, color=cores, edgecolor='white',
                    linewidth=1.5, width=0.55, zorder=3)

    for barra, val in zip(barras, medias_us):
        ax.text(barra.get_x() + barra.get_width() / 2,
                barra.get_height() + max(medias_us) * 0.01,
                f"{val:.1f} µs",
                ha='center', va='bottom', fontsize=10, fontweight='bold',
                color='#2C3E50')

    ax.set_title(f"Comparação de Tempos de Pesquisa — {n_livros} Registos",
                 fontsize=14, fontweight='bold', pad=15, color='#2C3E50')
    ax.set_xlabel("Método de Pesquisa", fontsize=11, color='#555')
    ax.set_ylabel("Tempo Médio (µs)", fontsize=11, color='#555')
    ax.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
    ax.set_ylim(0, max(medias_us) * 1.25)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    caminho = f"{OUTPUT_DIR}/grafico_barras_comparativo.png"
    plt.savefig(caminho, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Gráfico de barras guardado: {caminho}")
    return caminho


# ─────────────────────────────────────────────────────────────────────
#  GRÁFICO 2 — Escalabilidade (múltiplos volumes)
# ─────────────────────────────────────────────────────────────────────

def grafico_escalabilidade():
    volumes = [100, 250, 500, 1000]
    dados = {m: [] for m in NOMES}

    for n in volumes:
        print(f"  Benchmark para {n} registos...")
        sistema, livros = construir_sistema(n)
        tabela = benchmark(sistema, livros, 50)
        for m in NOMES:
            dados[m].append(tabela[m]["media_ns"] / 1000)

    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor('#F8F9FA')
    ax.set_facecolor('#FFFFFF')

    marcadores = ['o', 's', '^', 'D']
    for (metodo, nome), marcador in zip(NOMES.items(), marcadores):
        ax.plot(volumes, dados[metodo], marker=marcador,
                color=CORES[metodo], label=nome,
                linewidth=2, markersize=8, zorder=3)

    ax.set_title("Escalabilidade dos Algoritmos de Pesquisa",
                 fontsize=14, fontweight='bold', pad=15, color='#2C3E50')
    ax.set_xlabel("Número de Registos", fontsize=11, color='#555')
    ax.set_ylabel("Tempo Médio (µs)", fontsize=11, color='#555')
    ax.legend(fontsize=10, framealpha=0.9)
    ax.grid(linestyle='--', alpha=0.5, zorder=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_xticks(volumes)

    plt.tight_layout()
    caminho = f"{OUTPUT_DIR}/grafico_escalabilidade.png"
    plt.savefig(caminho, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Gráfico de escalabilidade guardado: {caminho}")
    return caminho, dados, volumes


# ─────────────────────────────────────────────────────────────────────
#  DIAGRAMA BST (15 nós)
# ─────────────────────────────────────────────────────────────────────

def diagrama_bst():
    """
    Visualiza uma BST com 15 nós usando matplotlib.
    Os valores são números inteiros inseridos numa ordem que
    produz uma árvore razoavelmente equilibrada.
    """
    # Inserção em ordem que não degenera a árvore
    valores = [50, 30, 70, 20, 40, 60, 80,
               10, 25, 35, 45, 55, 65, 75, 90]

    # Construir a árvore e calcular posições
    nos = {}  # valor -> (x, y)
    arestas = []

    def inserir(val, pai=None, lado=None, profundidade=0, esq=0, dir=1):
        mid = (esq + dir) / 2
        nos[val] = (mid, -profundidade)
        if pai is not None:
            arestas.append((pai, val))
        return mid

    def construir(vals, pai=None, lado=None, prof=0, esq=0.0, dir=1.0):
        if not vals:
            return
        raiz_val = vals[0]
        mid = inserir(raiz_val, pai, lado, prof, esq, dir)
        menores = [v for v in vals[1:] if v < raiz_val]
        maiores = [v for v in vals[1:] if v > raiz_val]
        construir(sorted(menores), raiz_val, 'L', prof + 1, esq, mid)
        construir(sorted(maiores), raiz_val, 'R', prof + 1, mid, dir)

    construir(sorted(valores))

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor('#F8F9FA')
    ax.set_facecolor('#FAFAFA')

    # Desenhar arestas
    for (pai, filho) in arestas:
        x1, y1 = nos[pai]
        x2, y2 = nos[filho]
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=1.5, alpha=0.6, zorder=1)

    # Desenhar nós
    raiz_val = 50
    for val, (x, y) in nos.items():
        cor = "#C0392B" if val == raiz_val else "#2980B9"
        circulo = plt.Circle((x, y), 0.035, color=cor, zorder=2)
        ax.add_patch(circulo)
        ax.text(x, y, str(val), ha='center', va='center',
                fontsize=9, fontweight='bold', color='white', zorder=3)

    # Legenda
    raiz_patch = mpatches.Patch(color='#C0392B', label='Raiz (50)')
    no_patch = mpatches.Patch(color='#2980B9', label='Nó interno/folha')
    ax.legend(handles=[raiz_patch, no_patch], loc='upper right', fontsize=9)

    ax.set_title("Árvore Binária de Pesquisa (BST) — 15 nós\n"
                 "Percurso In-Ordem: 10, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90",
                 fontsize=12, fontweight='bold', color='#2C3E50')
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-4.5, 0.5)
    ax.axis('off')

    plt.tight_layout()
    caminho = f"{OUTPUT_DIR}/diagrama_bst_15nos.png"
    plt.savefig(caminho, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Diagrama BST guardado: {caminho}")
    return caminho


if __name__ == "__main__":
    print("\n── Gráfico 1: Barras comparativas (500 registos) ──")
    sistema, livros = construir_sistema(500)
    tabela = benchmark(sistema, livros, 100)
    grafico_barras(tabela)

    print("\n── Gráfico 2: Escalabilidade ──")
    grafico_escalabilidade()

    print("\n── Gráfico 3: Diagrama BST 15 nós ──")
    diagrama_bst()

    print("\nTodos os gráficos gerados com sucesso!")
