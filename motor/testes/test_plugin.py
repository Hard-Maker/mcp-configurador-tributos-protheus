# Testes do empacotamento como plugin do Claude Code (skill portátil). Rodar na raiz do repositório:
#
#   python3 -I motor/testes/test_plugin.py
#
# Conferem os dois manifestos de .claude-plugin/ e os textos de skills/. Não usam dado de cliente.

import json
import os
import re
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS = os.path.join(RAIZ, "skills")
MANIFESTOS = os.path.join(RAIZ, ".claude-plugin")
sys.dont_write_bytecode = True

NOME_PLUGIN = "configurador-tributos"
NOME_CATALOGO = "configurador-tributos-protheus"
SKILL = os.path.join(SKILLS, "mapeamento", "SKILL.md")
REFERENCIA = os.path.join(SKILLS, "mapeamento", "referencia")

# Scripts que a skill roda e as formas do comando Python que ela aceita (python3, python, py -3).
SCRIPTS_DA_SKILL = ("filtrar", "extrair", "mapa", "gerar", "consultar", "localizar", "planilha", "conferir")
FORMAS_DO_PYTHON = ("python3", "python", "py -3")
LIMITE_DESCRICAO = 1024

# Tudo o que o allowed-tools do SKILL.md pode pré-aprovar, como texto exato de cada regra. Nada de curinga no lugar
# do script ou das opções do Python, e nenhuma regra com "git -C": o "*" casaria opções globais do git, como
# "-c core.fsmonitor=<comando>", que executam comandos arbitrários (revisão final, 19/12/2026).
REGRAS_DO_MOTOR = tuple('Bash(%s -I -B "${CLAUDE_PLUGIN_ROOT}/motor/%s.py" *)' % (python, script)
                        for script in SCRIPTS_DA_SKILL for python in FORMAS_DO_PYTHON)
REGRAS_FORA_DO_MOTOR = (
    "Bash(python3 --version)",
    "Bash(python --version)",
    "Bash(py -3 --version)",
    "Bash(git rev-parse --show-toplevel)",
    "Bash(git check-ignore -q *)",
)
REGRAS_PERMITIDAS = REGRAS_DO_MOTOR + REGRAS_FORA_DO_MOTOR

# Skill da planilha de cenários de testes: roda o cenarios.py e, quando falta a pasta de execução, o filtro, a
# extração e o localizar.py. As mesmas regras fora do motor (versão do Python e as duas conferências de git).
SKILL_CENARIOS = os.path.join(SKILLS, "cenarios-de-teste", "SKILL.md")
REFERENCIA_CENARIOS = os.path.join(SKILLS, "cenarios-de-teste", "referencia")
SCRIPTS_DA_SKILL_CENARIOS = ("cenarios", "filtrar", "extrair", "localizar")
REGRAS_PERMITIDAS_CENARIOS = tuple('Bash(%s -I -B "${CLAUDE_PLUGIN_ROOT}/motor/%s.py" *)' % (python, script)
                                   for script in SCRIPTS_DA_SKILL_CENARIOS
                                   for python in FORMAS_DO_PYTHON) + REGRAS_FORA_DO_MOTOR
# Referência citada pela skill de cenários: a dela, não as da skill mapeamento (python.md, gerar.md).
REFERENCIA_CITADA_CENARIOS = re.compile(r"(?<!mapeamento/)referencia/([\w-]+\.(?:md|sql))")

# Skill das consultas do ERP: só o cenarios.py e as conferências fora do motor. As referências são as da skill de
# cenários; ela não tem pasta própria, para não haver segunda cópia do SQL.
SKILL_CONSULTAS = os.path.join(SKILLS, "consultas-erp", "SKILL.md")
REGRAS_PERMITIDAS_CONSULTAS = tuple('Bash(%s -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)' % python
                                    for python in FORMAS_DO_PYTHON) + REGRAS_FORA_DO_MOTOR

# Chamada de script do motor: o comando Python, as opções dele e o caminho do script.
CHAMADA_DO_MOTOR = re.compile(
    r"(?:^|(?<=[\s`(\"']))(?:python3|python|py -3)((?:\s+-[A-Za-z0-9]+)*)\s+"
    r"\"?(?:\$\{CLAUDE_PLUGIN_ROOT\}/|<plugin>/)?motor/[\w-]+\.py")
SCRIPT_DO_MOTOR = re.compile(r"motor/[\w-]+\.py")
REFERENCIA_CITADA = re.compile(r"referencia/([\w-]+\.md)")

# Caminho entre aspas duplas: vem inteiro, com espaço e parêntese (o modelo da planilha se chama "(Cliente) - ...").
CAMINHO_ENTRE_ASPAS = re.compile(r'"\$\{CLAUDE_PLUGIN_ROOT\}/([^"\n]+)"')
# Nas referências o caminho do plugin é o marcador <plugin>: o Claude Code só troca ${CLAUDE_PLUGIN_ROOT} no texto
# do SKILL.md e nas regras de allowed-tools, não nos arquivos que o assistente abre depois. O SKILL.md define o
# marcador numa frase que, depois da troca, diz qual é a pasta.
MARCADOR = "<plugin>"
MARCADOR_ENTRE_ASPAS = re.compile(r'"<plugin>/([^"\n]+)"')
DEFINICAO_DO_MARCADOR = re.compile(r'<plugin>[^\n]*"\$\{CLAUDE_PLUGIN_ROOT\}"')
# Caminho sem aspas: vai até espaço, aspas, crase, parêntese, colchete, dois-pontos ou asterisco.
CAMINHO_SEM_ASPAS = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"'`()\[\]:*]+)")


def ler_json(nome):
    with open(os.path.join(MANIFESTOS, nome), encoding="utf-8") as f:
        return json.load(f)


def arquivos_de(pasta, sufixo=None):
    """Caminhos de todos os arquivos sob a pasta, em ordem fixa. Pasta que não existe não tem arquivo."""
    achados = []
    for dirpath, _dirnames, nomes in os.walk(pasta):
        for nome in nomes:
            if sufixo is None or nome.endswith(sufixo):
                achados.append(os.path.join(dirpath, nome))
    return sorted(achados)


def caminhos_do_plugin(texto):
    """Caminhos citados depois de ${CLAUDE_PLUGIN_ROOT}/, relativos à raiz do plugin.

    Os que estão entre aspas duplas saem inteiros. Depois de tirá-los do texto, os que sobram
    (sem aspas) são cortados no primeiro espaço ou sinal, sem a pontuação final da frase.
    """
    entre_aspas = CAMINHO_ENTRE_ASPAS.findall(texto)
    resto = CAMINHO_ENTRE_ASPAS.sub(" ", texto)
    sem_aspas = [c.rstrip(".,;") for c in CAMINHO_SEM_ASPAS.findall(resto)]
    return entre_aspas + sem_aspas


def ler_texto(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


def frontmatter(texto):
    """Pares chave: valor do frontmatter YAML (o bloco entre as duas primeiras linhas ---).

    Leitura simples, sem biblioteca: valor na mesma linha da chave, ou lista de itens "- " abaixo dela.
    Devolve None quando o texto não começa com ---.
    """
    linhas = texto.split("\n")
    if not linhas or linhas[0].strip() != "---":
        return None
    campos, atual = {}, None
    for linha in linhas[1:]:
        if linha.strip() == "---":
            return campos
        item = re.match(r"\s+-\s+(.*)$", linha)
        if item and atual is not None:
            campos[atual] = (campos[atual] if isinstance(campos[atual], list) else []) + [_sem_aspas(item.group(1))]
            continue
        chave = re.match(r"([\w-]+):\s*(.*)$", linha)
        if chave:
            atual = chave.group(1)
            campos[atual] = _sem_aspas(chave.group(2))
    return None


def _sem_aspas(valor):
    valor = valor.strip()
    if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "'\"":
        return valor[1:-1]
    return valor


def caminhos_sem_aspas(texto):
    """Ocorrências de ${CLAUDE_PLUGIN_ROOT}/ ou <plugin>/ que não começam um caminho entre aspas duplas."""
    resto = MARCADOR_ENTRE_ASPAS.sub(" ", CAMINHO_ENTRE_ASPAS.sub(" ", texto))
    return [linha.strip() for linha in resto.split("\n")
            if "${CLAUDE_PLUGIN_ROOT}/" in linha or MARCADOR + "/" in linha]


def caminhos_do_marcador(texto):
    """Caminhos citados como "<plugin>/...", relativos à raiz do plugin."""
    return MARCADOR_ENTRE_ASPAS.findall(texto)


def linhas_de_comando(texto):
    """Linhas que chamam um script do motor: as de bloco de código que citam motor/*.py e as que têm o
    comando Python seguido do script."""
    achadas, no_bloco = [], False
    for linha in texto.split("\n"):
        if linha.lstrip().startswith("```"):
            no_bloco = not no_bloco
            continue
        if SCRIPT_DO_MOTOR.search(linha) and (no_bloco or CHAMADA_DO_MOTOR.search(linha)):
            achadas.append(linha)
    return achadas


def chamadas_sem_modo_isolado(texto):
    """Linhas de comando em que alguma chamada do motor não tem -I (ou que não têm o comando Python)."""
    ruins = []
    for linha in linhas_de_comando(texto):
        opcoes = [m.group(1).split() for m in CHAMADA_DO_MOTOR.finditer(linha)]
        if not opcoes or any("-I" not in o for o in opcoes):
            ruins.append(linha.strip())
    return ruins


def regras_fora_da_lista(regras):
    """As regras de allowed-tools que não estão, com o texto exato, em REGRAS_PERMITIDAS."""
    return [r for r in regras if r not in REGRAS_PERMITIDAS]


class TestManifestos(unittest.TestCase):
    def test_manifestos_coerentes(self):
        plugin = ler_json("plugin.json")
        catalogo = ler_json("marketplace.json")

        self.assertEqual(plugin["name"], NOME_PLUGIN)
        self.assertTrue(plugin.get("version"), "plugin.json precisa de version")

        self.assertEqual(catalogo["name"], NOME_CATALOGO)
        self.assertTrue(catalogo["owner"]["name"], "marketplace.json precisa de owner.name")
        self.assertEqual(len(catalogo["plugins"]), 1)
        entrada = catalogo["plugins"][0]
        self.assertEqual(entrada["name"], NOME_PLUGIN)
        self.assertEqual(entrada["source"], "./")
        self.assertNotIn("version", entrada, "a versão fica só no plugin.json")


class TestSkills(unittest.TestCase):
    def test_caminhos_da_skill_existem(self):
        for md in arquivos_de(SKILLS, ".md"):
            relativo = os.path.relpath(md, RAIZ)
            for caminho in caminhos_do_plugin(ler_texto(md)):
                with self.subTest(arquivo=relativo, caminho=caminho):
                    self.assertTrue(os.path.exists(os.path.join(RAIZ, caminho)),
                                    "não existe no repositório: " + caminho)

    def test_skill_nao_cita_clientes(self):
        for arquivo in arquivos_de(SKILLS):
            with self.subTest(arquivo=os.path.relpath(arquivo, RAIZ)):
                self.assertNotIn("clientes/", ler_texto(arquivo).replace("\\", "/"))

    def test_frontmatter(self):
        self.assertTrue(os.path.isfile(SKILL), "falta skills/mapeamento/SKILL.md")
        campos = frontmatter(ler_texto(SKILL))
        self.assertIsNotNone(campos, "SKILL.md precisa começar com frontmatter YAML entre linhas ---")
        self.assertEqual(campos.get("name"), "mapeamento")
        descricao = campos.get("description")
        self.assertIsInstance(descricao, str)
        self.assertTrue(0 < len(descricao) <= LIMITE_DESCRICAO, "description vazia ou longa demais")
        for termo in ("mapa tributário", "planilha de mapeamento", "Configurador de Tributos"):
            self.assertIn(termo, descricao)
        regras = campos.get("allowed-tools")
        self.assertIsInstance(regras, list, "allowed-tools como lista de regras")
        for script in SCRIPTS_DA_SKILL:
            for python in FORMAS_DO_PYTHON:
                regra = 'Bash(%s -I -B "${CLAUDE_PLUGIN_ROOT}/motor/%s.py" *)' % (python, script)
                with self.subTest(regra=regra):
                    self.assertIn(regra, regras)

    def test_allowed_tools_so_tem_regras_da_lista(self):
        """Nenhuma regra fora da lista explícita: nem git -C, nem curinga a mais, nem script ou opção que a lista não
        prevê. Conferir só a presença das regras do motor (test_frontmatter) não pegaria uma regra a mais."""
        campos = frontmatter(ler_texto(SKILL))
        self.assertIsNotNone(campos, "SKILL.md precisa começar com frontmatter YAML entre linhas ---")
        regras = campos.get("allowed-tools")
        self.assertIsInstance(regras, list, "allowed-tools como lista de regras")
        self.assertEqual(regras_fora_da_lista(regras), [], "regra de allowed-tools fora da lista permitida")
        self.assertEqual(len(regras), len(set(regras)), "regra repetida em allowed-tools")
        self.assertEqual(sorted(set(REGRAS_PERMITIDAS) - set(regras)), [], "regra permitida que faltou em allowed-tools")
        for regra in regras:
            self.assertNotIn("git -C", regra)
            self.assertNotRegex(regra, r"git\s+-c\b")

    def test_caminhos_entre_aspas(self):
        for md in arquivos_de(SKILLS):
            with self.subTest(arquivo=os.path.relpath(md, RAIZ)):
                self.assertEqual(caminhos_sem_aspas(ler_texto(md)), [])

    def test_scripts_com_modo_isolado(self):
        for md in arquivos_de(SKILLS):
            with self.subTest(arquivo=os.path.relpath(md, RAIZ)):
                self.assertEqual(chamadas_sem_modo_isolado(ler_texto(md)), [])

    def test_referencias_usam_o_marcador(self):
        """${CLAUDE_PLUGIN_ROOT} não é trocado nas referências: ficaria literal e viraria caminho vazio no bash."""
        arquivos = arquivos_de(REFERENCIA) + arquivos_de(REFERENCIA_CENARIOS)
        self.assertTrue(arquivos_de(REFERENCIA), "falta a pasta referencia/")
        for arquivo in arquivos:
            texto = ler_texto(arquivo)
            with self.subTest(arquivo=os.path.relpath(arquivo, RAIZ)):
                self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", texto)
                for caminho in caminhos_do_marcador(texto):
                    self.assertTrue(os.path.exists(os.path.join(RAIZ, caminho)),
                                    "não existe no repositório: " + caminho)

    def test_skill_define_o_marcador(self):
        self.assertTrue(os.path.isfile(SKILL), "falta skills/mapeamento/SKILL.md")
        self.assertRegex(ler_texto(SKILL), DEFINICAO_DO_MARCADOR,
                         'o SKILL.md precisa dizer, numa linha, que <plugin> é "${CLAUDE_PLUGIN_ROOT}"')

    def test_referencias_citadas_existem(self):
        self.assertTrue(os.path.isfile(SKILL), "falta skills/mapeamento/SKILL.md")
        citadas = set(REFERENCIA_CITADA.findall(ler_texto(SKILL)))
        existentes = {os.path.basename(c) for c in arquivos_de(REFERENCIA)}
        self.assertTrue(existentes, "falta a pasta referencia/ com os arquivos da skill")
        self.assertEqual(sorted(citadas - existentes), [], "citadas no SKILL.md e que não existem")
        self.assertEqual(sorted(existentes - citadas), [], "arquivos de referencia/ que o SKILL.md não cita")


class TestSkillCenarios(unittest.TestCase):
    """A skill cenarios-de-teste: comando à parte, que a mapeamento oferece ao fim e que roda a qualquer momento."""

    def campos(self):
        self.assertTrue(os.path.isfile(SKILL_CENARIOS), "falta skills/cenarios-de-teste/SKILL.md")
        campos = frontmatter(ler_texto(SKILL_CENARIOS))
        self.assertIsNotNone(campos, "SKILL.md precisa começar com frontmatter YAML entre linhas ---")
        return campos

    def test_frontmatter(self):
        campos = self.campos()
        self.assertEqual(campos.get("name"), "cenarios-de-teste")
        descricao = campos.get("description")
        self.assertIsInstance(descricao, str)
        self.assertTrue(0 < len(descricao) <= LIMITE_DESCRICAO, "description vazia ou longa demais")
        for termo in ("cenários de testes", "Configurador de Tributos", "pedido de venda", "mapeamento"):
            self.assertIn(termo, descricao)

    def test_allowed_tools_so_tem_regras_da_lista(self):
        regras = self.campos().get("allowed-tools")
        self.assertIsInstance(regras, list, "allowed-tools como lista de regras")
        self.assertEqual([r for r in regras if r not in REGRAS_PERMITIDAS_CENARIOS], [],
                         "regra de allowed-tools fora da lista permitida")
        self.assertEqual(len(regras), len(set(regras)), "regra repetida em allowed-tools")
        self.assertEqual(sorted(set(REGRAS_PERMITIDAS_CENARIOS) - set(regras)), [],
                         "regra permitida que faltou em allowed-tools")

    def test_skill_define_o_marcador(self):
        self.assertRegex(ler_texto(SKILL_CENARIOS), DEFINICAO_DO_MARCADOR)

    def test_referencias_citadas_existem(self):
        citadas = set(REFERENCIA_CITADA_CENARIOS.findall(ler_texto(SKILL_CENARIOS)))
        existentes = {os.path.basename(c) for c in arquivos_de(REFERENCIA_CENARIOS)}
        self.assertTrue(existentes, "falta a pasta referencia/ da skill de cenários")
        self.assertEqual(sorted(citadas - existentes), [], "citadas no SKILL.md e que não existem")
        self.assertEqual(sorted(existentes - citadas), [], "arquivos de referencia/ que o SKILL.md não cita")

    def test_modelo_existe(self):
        self.assertTrue(os.path.isfile(os.path.join(RAIZ, "docs", "(Projeto) - Cenarios de testes.xlsx")))

    def test_mapeamento_oferece_o_comando(self):
        comando = "/%s:cenarios-de-teste" % NOME_PLUGIN
        self.assertIn(comando, ler_texto(SKILL))
        self.assertIn(comando, ler_texto(os.path.join(REFERENCIA, "gerar.md")))


    def test_geracao_e_opcional_e_confere_premissas(self):
        texto = ler_texto(SKILL_CENARIOS)
        self.assertIn("**opcional**", texto)
        self.assertIn('motor/cenarios.py" premissas', texto)
        self.assertLess(texto.index("**Premissas.**"), texto.index("**Gravar e enviar.**"))
        self.assertIn("opcional", ler_texto(SKILL).split("Por último, pergunte")[1].split("\n")[0])

    def test_diagnostico_com_confianca_em_cada_linha(self):
        texto = ler_texto(os.path.join(REFERENCIA_CENARIOS, "diagnostico.md"))
        linhas = [l for l in texto.split("\n") if l.startswith("| ")][2:]
        self.assertGreaterEqual(len(linhas), 8)
        for linha in linhas:
            self.assertRegex(linha, r"`\[(confirmado|informado|observado|FAQ|TDN|código)\]` \|$")
        self.assertNotIn("[hipótese]", texto)

    def test_perguntas_do_fluxo(self):
        fluxo = ler_texto(SKILL_CENARIOS).split("## Fluxo")[1]
        for termo in ("Onde gerar", "Google Drive", "SharePoint", "onde estão os XMLs", "onde estão as planilhas de regras",
                      "Em que diretório estão os resultados das consultas?", "homologação ou produção"):
            self.assertIn(termo, fluxo)


class TestSkillConsultas(unittest.TestCase):
    """A skill consultas-erp: só as consultas e a leitura dos resultados, a qualquer momento."""

    def test_frontmatter_e_regras(self):
        campos = frontmatter(ler_texto(SKILL_CONSULTAS))
        self.assertIsNotNone(campos, "SKILL.md precisa começar com frontmatter YAML entre linhas ---")
        self.assertEqual(campos.get("name"), "consultas-erp")
        self.assertTrue(0 < len(campos["description"]) <= LIMITE_DESCRICAO, "description vazia ou longa demais")
        self.assertEqual(sorted(campos["allowed-tools"]), sorted(REGRAS_PERMITIDAS_CONSULTAS))

    def test_marcador_e_sem_copia_do_sql(self):
        texto = ler_texto(SKILL_CONSULTAS)
        self.assertRegex(texto, DEFINICAO_DO_MARCADOR)
        self.assertIn("skills/cenarios-de-teste/referencia/consultas-erp.sql", texto)
        self.assertNotIn("D_E_L_E_T_", texto)
        self.assertEqual([c for c in arquivos_de(SKILLS) if c.endswith(".sql")],
                         [os.path.join(REFERENCIA_CENARIOS, "consultas-erp.sql")])

    def test_cenarios_cita_o_comando(self):
        self.assertIn("/%s:consultas-erp" % NOME_PLUGIN, ler_texto(SKILL_CENARIOS))


class TestConferenciasDoTexto(unittest.TestCase):
    """As funções que os testes da skill usam, sobre textos montados aqui."""

    def test_frontmatter_com_lista(self):
        texto = ("---\nname: mapeamento\ndescription: Faz o mapa.\nallowed-tools:\n"
                 "  - 'Bash(python3 -I -B \"x\" *)'\n---\n# Corpo\n")
        self.assertEqual(frontmatter(texto), {"name": "mapeamento", "description": "Faz o mapa.",
                                              "allowed-tools": ['Bash(python3 -I -B "x" *)']})

    def test_sem_frontmatter(self):
        self.assertIsNone(frontmatter("# Título\n---\n"))
        self.assertIsNone(frontmatter("---\nname: x\n"))

    def test_caminho_sem_aspas_e_apontado(self):
        texto = 'Rode "${CLAUDE_PLUGIN_ROOT}/motor/gerar.py".\nVeja ${CLAUDE_PLUGIN_ROOT}/motor/LEIA-ME.md.'
        self.assertEqual(caminhos_sem_aspas(texto), ["Veja ${CLAUDE_PLUGIN_ROOT}/motor/LEIA-ME.md."])

    def test_marcador(self):
        texto = 'Rode "<plugin>/motor/gerar.py" e veja "<plugin>/docs/(Cliente) - X.xlsx".\nOu <plugin>/motor/mapa.py.'
        self.assertEqual(caminhos_do_marcador(texto), ["motor/gerar.py", "docs/(Cliente) - X.xlsx"])
        self.assertEqual(caminhos_sem_aspas(texto), ["Ou <plugin>/motor/mapa.py."])
        self.assertEqual(chamadas_sem_modo_isolado('python3 -B "<plugin>/motor/mapa.py" "exec"'),
                         ['python3 -B "<plugin>/motor/mapa.py" "exec"'])
        self.assertEqual(chamadas_sem_modo_isolado('python3 -I -B "<plugin>/motor/mapa.py" "exec"'), [])
        self.assertRegex('Nas referências, <plugin> é esta pasta: "${CLAUDE_PLUGIN_ROOT}".', DEFINICAO_DO_MARCADOR)

    def test_regras_fora_da_lista(self):
        boas = ['Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/gerar.py" *)',
                'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/consultar.py" *)',
                "Bash(git rev-parse --show-toplevel)", "Bash(git check-ignore -q *)", "Bash(python3 --version)"]
        self.assertEqual(regras_fora_da_lista(boas), [])
        ruins = ["Bash(git -C * rev-parse --show-toplevel)", "Bash(git -C * check-ignore -q *)",
                 "Bash(git -c core.fsmonitor=x rev-parse --show-toplevel)", "Bash(git rev-parse *)",
                 "Bash(git check-ignore -q)", 'Bash(python3 -I "${CLAUDE_PLUGIN_ROOT}/motor/gerar.py" *)',
                 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/retrospectiva.py" *)',
                 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/*" *)', "Bash(python3 *)", "Bash(*)", "Read(*)"]
        self.assertEqual(regras_fora_da_lista(boas + ruins), ruins)

    def test_modo_isolado(self):
        texto = "\n".join([
            'python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" "lote.zip"',
            'Rode `py -3 -B "${CLAUDE_PLUGIN_ROOT}/motor/mapa.py" "exec"` depois.',
            "O `motor/gerar.py` grava a planilha.",
            "```text",
            '"${CLAUDE_PLUGIN_ROOT}/motor/consultar.py" resumo "exec"',
            "python -I motor/localizar.py lote.zip \"Z0001 / 1\"",
            "```",
        ])
        self.assertEqual(chamadas_sem_modo_isolado(texto), [
            'Rode `py -3 -B "${CLAUDE_PLUGIN_ROOT}/motor/mapa.py" "exec"` depois.',
            '"${CLAUDE_PLUGIN_ROOT}/motor/consultar.py" resumo "exec"',
        ])


class TestExtracaoDeCaminhos(unittest.TestCase):
    MODELO = "docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx"

    def test_caminho_entre_aspas_vem_inteiro(self):
        texto = 'Copie "${CLAUDE_PLUGIN_ROOT}/' + self.MODELO + '" para a pasta de trabalho.'
        self.assertEqual(caminhos_do_plugin(texto), [self.MODELO])
        self.assertTrue(os.path.exists(os.path.join(RAIZ, self.MODELO)), "o modelo precisa existir no repositório")

    def test_nome_errado_entre_aspas_nao_passa_como_pasta(self):
        texto = '"${CLAUDE_PLUGIN_ROOT}/docs/(Cliente) - ERRADO.xlsx"'
        self.assertEqual(caminhos_do_plugin(texto), ["docs/(Cliente) - ERRADO.xlsx"])
        self.assertFalse(os.path.exists(os.path.join(RAIZ, "docs/(Cliente) - ERRADO.xlsx")))

    def test_caminho_sem_aspas_para_no_sinal(self):
        texto = "Veja `${CLAUDE_PLUGIN_ROOT}/motor/LEIA-ME.md`, depois ${CLAUDE_PLUGIN_ROOT}/conhecimento/00-inicio."
        self.assertEqual(caminhos_do_plugin(texto), ["motor/LEIA-ME.md", "conhecimento/00-inicio"])

    def test_regra_de_allowed_tools(self):
        texto = 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/consultar.py":*)'
        self.assertEqual(caminhos_do_plugin(texto), ["motor/consultar.py"])

    def test_aspas_e_sem_aspas_na_mesma_linha_nao_se_misturam(self):
        texto = '"${CLAUDE_PLUGIN_ROOT}/' + self.MODELO + '" e ${CLAUDE_PLUGIN_ROOT}/motor/gerar.py'
        self.assertEqual(caminhos_do_plugin(texto), [self.MODELO, "motor/gerar.py"])


if __name__ == "__main__":
    unittest.main()
