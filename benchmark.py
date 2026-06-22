"""
Gerador de dados sintéticos e motor de benchmark
para o Sistema de Gestão de Biblioteca.

Gera 500+ registos e mede tempos de pesquisa para:
  - Pesquisa sequencial (por título)
  - BST (por autor e por título)
  - Hash (por ISBN)
"""

import random
import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from biblioteca import Livro, Utilizador, SistemaGestãoBiblioteca

# ─────────────────────────────────────────────────────────────────────
#  DADOS PARA GERAÇÃO SINTÉTICA
# ─────────────────────────────────────────────────────────────────────

AUTORES = [
    "António Agostinho Neto", "Pepetela", "José Eduardo Agualusa",
    "Ondjaki", "Luandino Vieira", "Manuel Rui", "Arnaldo Santos",
    "Ana Paula Tavares", "Ruy Duarte de Carvalho", "João Melo",
    "Cormen Thomas", "Sedgewick Robert", "Knuth Donald",
    "Goodrich Michael", "Weiss Mark", "Skiena Steven",
    "Aho Alfred", "Ullman Jeffrey", "Hopcroft John",
    "Dijkstra Edsger", "Wirth Niklaus", "Hoare Charles",
    "Prata Stephen", "Stroustrup Bjarne", "Lippman Stanley",
]

TITULOS_BASE = [
    "Sagrada Esperança", "Mayombe", "O Ano em que Zumbi Tomou",
    "Bom Dia Camaradas", "Nós, os do Makulusu", "Quem me Dera Ser Onda",
    "Introduction to Algorithms", "The Art of Computer Programming",
    "Algorithms Fourth Edition", "Data Structures and Algorithms",
    "The Algorithm Design Manual", "Compilers Principles Techniques",
    "Programming Language Pragmatics", "Clean Code", "Refactoring",
    "Design Patterns", "The Pragmatic Programmer", "Code Complete",
    "Structure and Interpretation", "Operating System Concepts",
    "Computer Networks", "Database System Concepts",
    "Artificial Intelligence", "Machine Learning", "Deep Learning",
    "Discrete Mathematics", "Linear Algebra", "Calculus",
    "Probability and Statistics", "Graph Theory",
]

GENEROS = [
    "Literatura Angolana", "Ficção Científica", "Algoritmos",
    "Estruturas de Dados", "Sistemas Operativos", "Redes",
    "Base de Dados", "Inteligência Artificial", "Matemática",
    "Programação", "Poesia", "Romance",
]


def gerar_isbn() -> str:
    """Gera ISBN-13 sintético."""
    digitos = [random.randint(0, 9) for _ in range(12)]
    checksum = (10 - sum((i % 2 + 1) * d for i, d in enumerate(digitos)) % 10) % 10
    return "978" + "".join(str(d) for d in digitos[:9]) + str(checksum)


def gerar_livros(n: int) -> list[Livro]:
    """Gera n livros sintéticos com dados únicos."""
    livros = []
    usados_isbn = set()
    usados_titulo = set()

    for i in range(n):
        # ISBN único
        isbn = gerar_isbn()
        while isbn in usados_isbn:
            isbn = gerar_isbn()
        usados_isbn.add(isbn)

        # Título único (base + sufixo numérico)
        base = random.choice(TITULOS_BASE)
        titulo = f"{base} Vol.{i + 1}"
        while titulo in usados_titulo:
            titulo = f"{base} Ed.{random.randint(1, 9999)}"
        usados_titulo.add(titulo)

        autor = random.choice(AUTORES)
        genero = random.choice(GENEROS)
        ano = random.randint(1960, 2024)
        disponivel = random.choice([True, True, True, False])  # 75% disponível

        livros.append(Livro(isbn, titulo, autor, genero, ano, disponivel))

    return livros


def gerar_utilizadores(n: int) -> list[Utilizador]:
    """Gera n utilizadores sintéticos."""
    nomes = [
        "Adão Silva", "Beatriz Santos", "Carlos Mendes", "Diana Costa",
        "Eduardo Ferreira", "Filomena Lopes", "Gabriel Neto", "Helena Martins",
        "Ivan Rodrigues", "Joana Pereira", "Kevin Sousa", "Luciana Alves",
        "Manuel Gomes", "Natália Cruz", "Oscar Ribeiro", "Paula Machado",
        "Quirino Fernandes", "Rosa Carvalho", "Sérgio Oliveira", "Teresa Lima",
    ]
    utilizadores = []
    for i in range(n):
        codigo = f"U{i + 1:04d}"
        nome = nomes[i % len(nomes)] + f" {i + 1}"
        utilizadores.append(Utilizador(codigo, nome))
    return utilizadores


# ─────────────────────────────────────────────────────────────────────
#  MOTOR DE BENCHMARK
# ─────────────────────────────────────────────────────────────────────

def medir_tempo_ns(funcao, *args) -> int:
    """Mede tempo de execução em nanosegundos."""
    inicio = time.perf_counter_ns()
    resultado = funcao(*args)
    fim = time.perf_counter_ns()
    return fim - inicio, resultado


def benchmark(sistema: SistemaGestãoBiblioteca,
              livros: list[Livro],
              num_consultas: int = 100) -> dict:
    """
    Executa num_consultas pesquisas aleatórias para cada método
    e devolve tempos médios, mínimos e máximos em nanosegundos.
    """
    # Seleccionar amostra aleatória dos livros existentes
    amostra = random.sample(livros, min(num_consultas, len(livros)))

    resultados = {
        "sequencial": {"tempos": [], "encontrados": 0},
        "bst_titulo": {"tempos": [], "encontrados": 0},
        "bst_autor":  {"tempos": [], "encontrados": 0},
        "hash_isbn":  {"tempos": [], "encontrados": 0},
    }

    for livro in amostra:
        # 1. Pesquisa Sequencial por título
        t, r = medir_tempo_ns(sistema.pesquisar_por_titulo_sequencial, livro.titulo)
        resultados["sequencial"]["tempos"].append(t)
        if r:
            resultados["sequencial"]["encontrados"] += 1

        # 2. BST por título
        t, r = medir_tempo_ns(sistema.pesquisar_por_titulo_bst, livro.titulo)
        resultados["bst_titulo"]["tempos"].append(t)
        if r:
            resultados["bst_titulo"]["encontrados"] += 1

        # 3. BST por autor
        t, r = medir_tempo_ns(sistema.pesquisar_por_autor_bst, livro.autor)
        resultados["bst_autor"]["tempos"].append(t)
        if r:
            resultados["bst_autor"]["encontrados"] += 1

        # 4. Hash por ISBN
        t, r = medir_tempo_ns(sistema.pesquisar_por_isbn, livro.isbn)
        resultados["hash_isbn"]["tempos"].append(t)
        if r:
            resultados["hash_isbn"]["encontrados"] += 1

    # Calcular estatísticas
    tabela = {}
    for metodo, dados in resultados.items():
        ts = dados["tempos"]
        tabela[metodo] = {
            "media_ns":   round(sum(ts) / len(ts)),
            "minimo_ns":  min(ts),
            "maximo_ns":  max(ts),
            "total_ns":   sum(ts),
            "encontrados": dados["encontrados"],
            "consultas":  len(ts),
        }
    return tabela


def construir_sistema(n_livros: int = 500) -> tuple:
    """Constrói o sistema com n_livros e devolve (sistema, livros)."""
    sistema = SistemaGestãoBiblioteca()
    livros = gerar_livros(n_livros)
    utilizadores = gerar_utilizadores(20)

    for livro in livros:
        sistema.registar_livro(livro)
    for utilizador in utilizadores:
        sistema.registar_utilizador(utilizador)

    return sistema, livros


def imprimir_tabela_resultados(tabela: dict, n_livros: int):
    """Imprime tabela comparativa no terminal."""
    nomes = {
        "sequencial": "Pesquisa Sequencial",
        "bst_titulo": "BST (Título)",
        "bst_autor":  "BST (Autor)",
        "hash_isbn":  "Hash (ISBN)",
    }
    complexidades = {
        "sequencial": "O(n)",
        "bst_titulo": "O(log n) médio",
        "bst_autor":  "O(log n) médio",
        "hash_isbn":  "O(1) amortizado",
    }

    print(f"\n{'='*80}")
    print(f"  BENCHMARK – {n_livros} registos | 100 consultas por método")
    print(f"{'='*80}")
    print(f"{'Método':<25} {'Complexidade':<18} {'Média (ns)':>12} {'Mín (ns)':>10} {'Máx (ns)':>10}")
    print(f"{'-'*80}")

    for chave, stats in tabela.items():
        print(f"{nomes[chave]:<25} {complexidades[chave]:<18} "
              f"{stats['media_ns']:>12,} {stats['minimo_ns']:>10,} {stats['maximo_ns']:>10,}")

    print(f"{'='*80}\n")


if __name__ == "__main__":
    print("A construir sistema com 500 livros...")
    sistema, livros = construir_sistema(500)

    print(f"Sistema construído: {len(sistema.livros)} livros registados.")
    print(f"Estatísticas: {sistema.estatisticas()}\n")

    print("A executar benchmark (100 consultas por método)...")
    tabela = benchmark(sistema, livros, 100)
    imprimir_tabela_resultados(tabela, 500)
