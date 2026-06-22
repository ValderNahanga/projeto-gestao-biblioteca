"""
Sistema Inteligente de Gestão de Biblioteca
Usando Árvores Binárias de Pesquisa (BST) e Tabelas de Hash

Disciplina: Estrutura de Dados e Algoritmos II
Universidade Internacional do Cuanza – Campus Bié
Ano Académico 2025–2026
"""

import random
import time
import string


# ─────────────────────────────────────────────────────────────────────
#  MODELOS DE DADOS
# ─────────────────────────────────────────────────────────────────────

class Livro:
    """Representa um livro na biblioteca."""

    def __init__(self, isbn: str, titulo: str, autor: str,
                 genero: str, ano: int, disponivel: bool = True):
        self.isbn = isbn
        self.titulo = titulo
        self.autor = autor
        self.genero = genero
        self.ano = ano
        self.disponivel = disponivel

    def __repr__(self):
        estado = "Disponível" if self.disponivel else "Emprestado"
        return (f"[{self.isbn}] '{self.titulo}' — {self.autor} "
                f"({self.ano}) | {estado}")


class Utilizador:
    """Representa um utilizador registado na biblioteca."""

    def __init__(self, codigo: str, nome: str):
        self.codigo = codigo
        self.nome = nome
        self.historico_emprestimos: list[str] = []  # lista de ISBNs

    def registar_emprestimo(self, isbn: str):
        self.historico_emprestimos.append(isbn)

    def __repr__(self):
        return (f"[{self.codigo}] {self.nome} | "
                f"Empréstimos: {len(self.historico_emprestimos)}")


# ─────────────────────────────────────────────────────────────────────
#  ÁRVORE BINÁRIA DE PESQUISA (BST)
# ─────────────────────────────────────────────────────────────────────

class NoBST:
    """Nó de uma Árvore Binária de Pesquisa."""

    def __init__(self, chave: str, livro: Livro):
        self.chave = chave      # chave de ordenação (autor ou título)
        self.livro = livro
        self.esquerda = None
        self.direita = None


class ArvoreBST:
    """
    Árvore Binária de Pesquisa (BST).
    Suporta inserção, remoção e percursos (in-ordem, pré-ordem, pós-ordem).
    Complexidade média: O(log n) para inserção/pesquisa;
    Pior caso (degenerada): O(n).
    """

    def __init__(self):
        self.raiz = None
        self.total_nos = 0

    # ── Inserção ──────────────────────────────────────────────────────
    def inserir(self, chave: str, livro: Livro):
        self.raiz = self._inserir_rec(self.raiz, chave.lower(), livro)
        self.total_nos += 1

    def _inserir_rec(self, no: NoBST, chave: str, livro: Livro) -> NoBST:
        if no is None:
            return NoBST(chave, livro)
        if chave < no.chave:
            no.esquerda = self._inserir_rec(no.esquerda, chave, livro)
        elif chave > no.chave:
            no.direita = self._inserir_rec(no.direita, chave, livro)
        # chave igual: actualiza livro
        else:
            no.livro = livro
        return no

    # ── Pesquisa ──────────────────────────────────────────────────────
    def pesquisar(self, chave: str) -> Livro | None:
        no = self._pesquisar_rec(self.raiz, chave.lower())
        return no.livro if no else None

    def _pesquisar_rec(self, no: NoBST, chave: str) -> NoBST | None:
        if no is None or no.chave == chave:
            return no
        if chave < no.chave:
            return self._pesquisar_rec(no.esquerda, chave)
        return self._pesquisar_rec(no.direita, chave)

    # ── Remoção ───────────────────────────────────────────────────────
    def remover(self, chave: str):
        self.raiz, removido = self._remover_rec(self.raiz, chave.lower())
        if removido:
            self.total_nos -= 1

    def _remover_rec(self, no: NoBST, chave: str):
        if no is None:
            return no, False
        removido = False
        if chave < no.chave:
            no.esquerda, removido = self._remover_rec(no.esquerda, chave)
        elif chave > no.chave:
            no.direita, removido = self._remover_rec(no.direita, chave)
        else:
            removido = True
            if no.esquerda is None:
                return no.direita, removido
            elif no.direita is None:
                return no.esquerda, removido
            # Dois filhos: substitui pelo sucessor in-ordem
            sucessor = self._minimo(no.direita)
            no.chave = sucessor.chave
            no.livro = sucessor.livro
            no.direita, _ = self._remover_rec(no.direita, sucessor.chave)
        return no, removido

    def _minimo(self, no: NoBST) -> NoBST:
        while no.esquerda:
            no = no.esquerda
        return no

    # ── Percursos ─────────────────────────────────────────────────────
    def in_ordem(self) -> list[Livro]:
        resultado = []
        self._in_ordem_rec(self.raiz, resultado)
        return resultado

    def _in_ordem_rec(self, no: NoBST, resultado: list):
        if no:
            self._in_ordem_rec(no.esquerda, resultado)
            resultado.append(no.livro)
            self._in_ordem_rec(no.direita, resultado)

    def pre_ordem(self) -> list[Livro]:
        resultado = []
        self._pre_ordem_rec(self.raiz, resultado)
        return resultado

    def _pre_ordem_rec(self, no: NoBST, resultado: list):
        if no:
            resultado.append(no.livro)
            self._pre_ordem_rec(no.esquerda, resultado)
            self._pre_ordem_rec(no.direita, resultado)

    def pos_ordem(self) -> list[Livro]:
        resultado = []
        self._pos_ordem_rec(self.raiz, resultado)
        return resultado

    def _pos_ordem_rec(self, no: NoBST, resultado: list):
        if no:
            self._pos_ordem_rec(no.esquerda, resultado)
            self._pos_ordem_rec(no.direita, resultado)
            resultado.append(no.livro)

    # ── Altura (útil para análise) ────────────────────────────────────
    def altura(self) -> int:
        return self._altura_rec(self.raiz)

    def _altura_rec(self, no: NoBST) -> int:
        if no is None:
            return 0
        return 1 + max(self._altura_rec(no.esquerda),
                       self._altura_rec(no.direita))

    def __len__(self):
        return self.total_nos


# ─────────────────────────────────────────────────────────────────────
#  TABELA DE HASH (endereçamento aberto – sondagem linear)
# ─────────────────────────────────────────────────────────────────────

class TabelaHash:
    """
    Tabela de Hash com endereçamento aberto e sondagem linear.
    Função de hash polinomial aplicada à string da chave.
    Redimensiona automaticamente quando factor_carga > 0.7.

    Complexidade:
      - Inserção/Pesquisa: O(1) amortizado; O(n) pior caso (colisões excessivas)
      - Factor de carga ideal: < 0.7
    """

    VAZIO = None
    REMOVIDO = "__REMOVIDO__"

    def __init__(self, capacidade: int = 1024):
        self.capacidade = capacidade
        self.tabela: list = [self.VAZIO] * capacidade
        self.total = 0
        self.colisoes = 0

    # ── Função de Hash ────────────────────────────────────────────────
    def _hash(self, chave: str) -> int:
        """Hash polinomial: h = Σ(ord(c) * 31^i) mod capacidade."""
        h = 0
        primo = 31
        for i, c in enumerate(chave):
            h = (h + ord(c) * (primo ** i)) % self.capacidade
        return h

    # ── Inserção ──────────────────────────────────────────────────────
    def inserir(self, chave: str, livro: Livro):
        if self.factor_carga() > 0.7:
            self._redimensionar()
        idx = self._hash(chave)
        for i in range(self.capacidade):
            pos = (idx + i) % self.capacidade
            if i > 0:
                self.colisoes += 1
            if self.tabela[pos] in (self.VAZIO, self.REMOVIDO):
                self.tabela[pos] = (chave, livro)
                self.total += 1
                return
            if self.tabela[pos][0] == chave:
                self.tabela[pos] = (chave, livro)
                return

    # ── Pesquisa ──────────────────────────────────────────────────────
    def pesquisar(self, chave: str) -> Livro | None:
        idx = self._hash(chave)
        for i in range(self.capacidade):
            pos = (idx + i) % self.capacidade
            if self.tabela[pos] is self.VAZIO:
                return None
            if (self.tabela[pos] is not self.REMOVIDO and
                    self.tabela[pos][0] == chave):
                return self.tabela[pos][1]
        return None

    # ── Remoção ───────────────────────────────────────────────────────
    def remover(self, chave: str) -> bool:
        idx = self._hash(chave)
        for i in range(self.capacidade):
            pos = (idx + i) % self.capacidade
            if self.tabela[pos] is self.VAZIO:
                return False
            if (self.tabela[pos] is not self.REMOVIDO and
                    self.tabela[pos][0] == chave):
                self.tabela[pos] = self.REMOVIDO
                self.total -= 1
                return True
        return False

    # ── Redimensionamento ─────────────────────────────────────────────
    def _redimensionar(self):
        nova_capacidade = self.capacidade * 2
        nova_tabela = TabelaHash(nova_capacidade)
        for entrada in self.tabela:
            if entrada not in (self.VAZIO, self.REMOVIDO):
                nova_tabela.inserir(entrada[0], entrada[1])
        self.tabela = nova_tabela.tabela
        self.capacidade = nova_capacidade

    def factor_carga(self) -> float:
        return self.total / self.capacidade

    def __len__(self):
        return self.total


# ─────────────────────────────────────────────────────────────────────
#  PESQUISA SEQUENCIAL
# ─────────────────────────────────────────────────────────────────────

def pesquisa_sequencial(lista_livros: list[Livro], titulo: str) -> Livro | None:
    """
    Pesquisa sequencial (linear) por título.
    Complexidade: O(n) em todos os casos.
    """
    titulo_lower = titulo.lower()
    for livro in lista_livros:
        if livro.titulo.lower() == titulo_lower:
            return livro
    return None


# ─────────────────────────────────────────────────────────────────────
#  SISTEMA DE GESTÃO DE BIBLIOTECA
# ─────────────────────────────────────────────────────────────────────

class SistemaGestãoBiblioteca:
    """
    Sistema integrado que combina:
      - Lista de livros (acesso sequencial)
      - BST por autor
      - BST por título
      - Tabela de Hash por ISBN
    """

    def __init__(self):
        self.livros: list[Livro] = []
        self.utilizadores: list[Utilizador] = []
        self.bst_autor = ArvoreBST()
        self.bst_titulo = ArvoreBST()
        self.hash_isbn = TabelaHash()

    # ── Registo de Livros ─────────────────────────────────────────────
    def registar_livro(self, livro: Livro):
        self.livros.append(livro)
        self.bst_autor.inserir(livro.autor, livro)
        self.bst_titulo.inserir(livro.titulo, livro)
        self.hash_isbn.inserir(livro.isbn, livro)

    # ── Registo de Utilizadores ───────────────────────────────────────
    def registar_utilizador(self, utilizador: Utilizador):
        self.utilizadores.append(utilizador)

    # ── Pesquisas ─────────────────────────────────────────────────────
    def pesquisar_por_isbn(self, isbn: str) -> Livro | None:
        return self.hash_isbn.pesquisar(isbn)

    def pesquisar_por_autor_bst(self, autor: str) -> Livro | None:
        return self.bst_autor.pesquisar(autor)

    def pesquisar_por_titulo_sequencial(self, titulo: str) -> Livro | None:
        return pesquisa_sequencial(self.livros, titulo)

    def pesquisar_por_titulo_bst(self, titulo: str) -> Livro | None:
        return self.bst_titulo.pesquisar(titulo)

    # ── Empréstimo ────────────────────────────────────────────────────
    def emprestar(self, isbn: str, codigo_utilizador: str) -> bool:
        livro = self.pesquisar_por_isbn(isbn)
        utilizador = next((u for u in self.utilizadores
                           if u.codigo == codigo_utilizador), None)
        if livro and utilizador and livro.disponivel:
            livro.disponivel = False
            utilizador.registar_emprestimo(isbn)
            return True
        return False

    def devolver(self, isbn: str) -> bool:
        livro = self.pesquisar_por_isbn(isbn)
        if livro and not livro.disponivel:
            livro.disponivel = True
            return True
        return False

    # ── Estatísticas ──────────────────────────────────────────────────
    def estatisticas(self) -> dict:
        return {
            "total_livros": len(self.livros),
            "total_utilizadores": len(self.utilizadores),
            "altura_bst_autor": self.bst_autor.altura(),
            "altura_bst_titulo": self.bst_titulo.altura(),
            "factor_carga_hash": round(self.hash_isbn.factor_carga(), 4),
            "colisoes_hash": self.hash_isbn.colisoes,
        }


# ─────────────────────────────────────────────────────────────────────
#  INTERFACE DE UTILIZADOR EM CONSOLA
# ─────────────────────────────────────────────────────────────────────

LINHA = "=" * 60
LINHA_FINA = "-" * 60


def _cabecalho():
    print(f"\n{LINHA}")
    print("   SISTEMA INTELIGENTE DE GESTÃO DE BIBLIOTECA")
    print("   Universidade Internacional do Cuanza — Bié")
    print(f"{LINHA}")


def _menu_principal():
    print(f"\n{LINHA_FINA}")
    print("  MENU PRINCIPAL")
    print(LINHA_FINA)
    print("  [1]  Registar livro")
    print("  [2]  Registar utilizador")
    print("  [3]  Pesquisar livro")
    print("  [4]  Emprestar livro")
    print("  [5]  Devolver livro")
    print("  [6]  Listar livros (ordem alfabética)")
    print("  [7]  Ver estatísticas do sistema")
    print("  [0]  Sair")
    print(LINHA_FINA)


def _menu_pesquisa():
    print(f"\n  Pesquisar por:")
    print("  [1]  ISBN  (Hash  — O(1) amortizado)")
    print("  [2]  Autor (BST   — O(log n) médio)")
    print("  [3]  Título — BST  (O(log n) médio)")
    print("  [4]  Título — Sequencial (O(n))")
    print("  [0]  Voltar")


def _mostrar_livro(livro, metodo: str, tempo_ns: int):
    if livro:
        print(f"\n  ✔ Livro encontrado [{metodo}] em {tempo_ns / 1000:.1f} µs")
        print(f"  ISBN       : {livro.isbn}")
        print(f"  Título     : {livro.titulo}")
        print(f"  Autor      : {livro.autor}")
        print(f"  Género     : {livro.genero}")
        print(f"  Ano        : {livro.ano}")
        print(f"  Estado     : {'Disponível' if livro.disponivel else 'Emprestado'}")
    else:
        print(f"\n  ✘ Livro não encontrado [{metodo}]")


def _input(prompt: str) -> str:
    return input(f"  {prompt}: ").strip()


def iniciar_consola(sistema=None):
    """
    Lança a interface de utilizador em consola.
    Se nenhum sistema for passado, cria um novo vazio.
    """
    if sistema is None:
        sistema = SistemaGestãoBiblioteca()

    _cabecalho()
    print(f"  Sistema iniciado com {len(sistema.livros)} livros "
          f"e {len(sistema.utilizadores)} utilizadores.\n")

    while True:
        _menu_principal()
        opcao = _input("Opção")

        # ── 1. Registar livro
        if opcao == "1":
            print(f"\n  {LINHA_FINA}")
            print("  REGISTAR LIVRO")
            isbn   = _input("ISBN")
            titulo = _input("Título")
            autor  = _input("Autor")
            genero = _input("Género")
            try:
                ano = int(_input("Ano de publicação"))
            except ValueError:
                print("  ✘ Ano inválido.")
                continue
            sistema.registar_livro(Livro(isbn, titulo, autor, genero, ano))
            print(f"\n  ✔ Livro '{titulo}' registado com sucesso.")

        # ── 2. Registar utilizador
        elif opcao == "2":
            print(f"\n  {LINHA_FINA}")
            print("  REGISTAR UTILIZADOR")
            codigo = _input("Código de utilizador")
            nome   = _input("Nome completo")
            sistema.registar_utilizador(Utilizador(codigo, nome))
            print(f"\n  ✔ Utilizador '{nome}' registado com sucesso.")

        # ── 3. Pesquisar livro
        elif opcao == "3":
            _menu_pesquisa()
            sub = _input("Opção de pesquisa")
            if sub == "1":
                isbn = _input("ISBN")
                t0 = time.perf_counter_ns()
                r  = sistema.pesquisar_por_isbn(isbn)
                _mostrar_livro(r, "Hash/ISBN", time.perf_counter_ns() - t0)
            elif sub == "2":
                autor = _input("Autor")
                t0 = time.perf_counter_ns()
                r  = sistema.pesquisar_por_autor_bst(autor)
                _mostrar_livro(r, "BST/Autor", time.perf_counter_ns() - t0)
            elif sub == "3":
                titulo = _input("Título")
                t0 = time.perf_counter_ns()
                r  = sistema.pesquisar_por_titulo_bst(titulo)
                _mostrar_livro(r, "BST/Título", time.perf_counter_ns() - t0)
            elif sub == "4":
                titulo = _input("Título")
                t0 = time.perf_counter_ns()
                r  = sistema.pesquisar_por_titulo_sequencial(titulo)
                _mostrar_livro(r, "Sequencial/Título", time.perf_counter_ns() - t0)
            elif sub == "0":
                continue
            else:
                print("  ✘ Opção inválida.")

        # ── 4. Emprestar livro
        elif opcao == "4":
            print(f"\n  {LINHA_FINA}")
            print("  EMPRESTAR LIVRO")
            isbn   = _input("ISBN do livro")
            codigo = _input("Código do utilizador")
            if sistema.emprestar(isbn, codigo):
                print(f"\n  ✔ Empréstimo registado com sucesso.")
            else:
                print(f"\n  ✘ Empréstimo não efectuado (livro indisponível, "
                      "ISBN inválido ou utilizador não encontrado).")

        # ── 5. Devolver livro
        elif opcao == "5":
            isbn = _input("ISBN do livro a devolver")
            if sistema.devolver(isbn):
                print(f"\n  ✔ Devolução registada. Livro disponível novamente.")
            else:
                print(f"\n  ✘ Devolução não efectuada (ISBN inválido ou livro já disponível).")

        # ── 6. Listar livros
        elif opcao == "6":
            livros = sistema.bst_autor.in_ordem()
            if not livros:
                print("\n  Nenhum livro registado.")
            else:
                print(f"\n  {LINHA_FINA}")
                print(f"  LISTA DE LIVROS — ordem alfabética por autor ({len(livros)} livros)")
                print(f"  {LINHA_FINA}")
                for i, l in enumerate(livros, 1):
                    estado = "✔" if l.disponivel else "✘"
                    print(f"  {i:>4}. [{estado}] {l.autor:<28} | {l.titulo[:32]:<32} | {l.ano}")
                    if i % 20 == 0 and i < len(livros):
                        cont = _input("Continuar? (s/n)")
                        if cont.lower() != "s":
                            break

        # ── 7. Estatísticas
        elif opcao == "7":
            stats = sistema.estatisticas()
            print(f"\n  {LINHA_FINA}")
            print("  ESTATÍSTICAS DO SISTEMA")
            print(f"  {LINHA_FINA}")
            print(f"  Total de livros           : {stats['total_livros']}")
            print(f"  Total de utilizadores     : {stats['total_utilizadores']}")
            print(f"  Altura BST (autores)      : {stats['altura_bst_autor']}")
            print(f"  Altura BST (títulos)      : {stats['altura_bst_titulo']}")
            print(f"  Factor de carga Hash      : {stats['factor_carga_hash']:.4f}")
            print(f"  Colisões registadas       : {stats['colisoes_hash']}")
            n = sistema.bst_autor.total_nos
            print(f"  Altura BST ideal (log₂n)  : ~{n.bit_length() if n > 0 else 0}")

        # ── 0. Sair
        elif opcao == "0":
            print(f"\n  Sistema encerrado. Até breve!\n")
            break

        else:
            print("  ✘ Opção inválida. Tente novamente.")


# ─────────────────────────────────────────────────────────────────────
#  PONTO DE ENTRADA
# ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from benchmark import construir_sistema
        print("  A carregar 500 livros de demonstração...")
        sistema_demo, _ = construir_sistema(500)
        iniciar_consola(sistema_demo)
    except ImportError:
        iniciar_consola()
