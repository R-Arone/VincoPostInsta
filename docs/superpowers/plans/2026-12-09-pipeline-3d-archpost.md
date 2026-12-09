# Pipeline 3D da Archpost Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Uma skill `archpost-3d` que, para qualquer projeto novo, leva um briefing até planta, modelo 3D, componentes do 3D Warehouse, renders Cycles e carrossel no Canva, com etapas escolhíveis e arquivos editáveis em cada uma.

**Architecture:** Um `pipeline.py` mantém um `pipeline.json` por projeto (etapas pedidas, status, entradas e saídas). Cada etapa é um módulo Python puro e testável, e a parte Blender fica em scripts `bpy` chamados por subprocesso. As etapas de texto e Canva reaproveitam `skills/archpost`.

**Tech Stack:** Python 3.9+, Pillow, pytest, Blender 4.2 (`bpy`, Cycles/OptiX), Node 20.9+ (já usado por `export_canva.mjs`).

**Spec:** `docs/superpowers/specs/2026-12-09-pipeline-3d-archpost-design.md`

## Global Constraints

- Pastas do projeto: `projetos/<slug>/NN-nome/` com `00-brief`, `01-planta`, `02-composicao`, `03-modelo`, `04-componentes`, `05-cameras`, `06-render`, `07-acabamento`, `08-conteudo`, `09-canva`. `projetos/` vai para o `.gitignore`.
- Render final 1080×1350 PNG, Cycles com OptiX. Blender 4.2 portátil no Windows.
- Textos de usuário em português do Brasil.
- O Blender lê COLLADA (.dae) e glTF, não .skp. O caminho SketchUp é SKP → DAE → Blender.
- Nada baixa do 3D Warehouse sem escolha e autorização do usuário. Cada componente registra URL, autor e licença.
- O pipeline não publica no Instagram.
- Python 3.9+ e Pillow 9.1+ (mesmo piso da skill atual). Sem dependências novas além de pytest para testes.
- Render conceitual nunca é apresentado como foto de obra real: a assinatura do slide diz "estudo conceitual".

## Review Focus

1. Etapa pedida sem entrada: lista os arquivos que faltam, sem traceback (Task 1).
2. Slug inválido ou projeto já existente: recusa sem sobrescrever nada (Task 1).
3. Blender ausente ou sem GPU OptiX: erro claro, e as etapas que não usam Blender continuam funcionando (Tasks 2 e 6).
4. Ambientes da planta sobrepostos ou fora do lote: erro com os nomes envolvidos (Task 3).
5. Componente sem licença ou URL, ou com escala fora do esperado: recusado (Task 5). Acabamento por IA que desloca paredes ou vãos: reprovado (Task 7).

---

### Task 1: Núcleo do pipeline (`pipeline.py`)

**Files:**
- Create: `skills/archpost-3d/scripts/pipeline.py`
- Create: `skills/archpost-3d/tests/test_pipeline.py`
- Create: `skills/archpost-3d/tests/conftest.py` (coloca `scripts/` no `sys.path`)
- Modify: `.gitignore` (adicionar `projetos/`)

**Interfaces:**
- Produces:
  - `@dataclass(frozen=True) class Stage: id: int; slug: str; inputs: tuple[str, ...]; outputs: tuple[str, ...]; needs_blender: bool; manual: bool`
  - `STAGES: tuple[Stage, ...]` com as 10 etapas (00 a 09). Entradas e saídas, relativas à pasta do projeto: 01 lê `00-brief/brief.json` e grava `01-planta/planta.json`, `01-planta/planta.png`; 03 lê `01-planta/planta.json` e grava `03-modelo/modelo.blend`, `modelo.glb`, `modelo.dae`; 04 lê `03-modelo/modelo.blend` e grava `04-componentes/escolhidos.json`, `04-componentes/modelo-componentes.blend`; 05 lê `.blend` e grava `05-cameras/cameras.json`; 06 lê `05-cameras/cameras.json` e grava `06-render/render.json`; 07 lê `06-render/render.json` e grava `07-acabamento/prompt.md`, `07-acabamento/verificacao.json`; 08 lê `02-composicao/storyboard.json` e grava `08-conteudo/composicao.json`, `08-conteudo/legenda.md`; 09 lê `08-conteudo/composicao.json` e grava `09-canva/LEIA-ME.md`. Etapas 00, 02 e 09 são `manual=True` (feitas pelo agente).
  - `init_project(root: Path, slug: str, etapas: Optional[list[int]] = None) -> Path`
  - `load_manifest(project: Path) -> dict` (chaves `slug`, `etapas`, `status: dict[str, str]` com valores `pendente|feito|falhou|bloqueado`)
  - `missing_inputs(project: Path, stage_id: int) -> list[str]`
  - `mark_stage(project: Path, stage_id: int, status: str) -> None`
  - `run_stages(project: Path, ids: list[int], runners: dict[int, Callable[[Path], None]]) -> dict[int, str]`
  - CLI: `python pipeline.py init <slug> [--etapas 1,3,5] [--raiz projetos]`, `status <slug>`, `run <slug> --etapas 3,5,6`.

- [ ] **Step 1: Write the failing tests** in `test_pipeline.py`:
  - `test_init_cria_pastas_e_manifesto`: após `init_project(tmp_path, "casa-teste", [3, 5])`, existem as 10 pastas e `load_manifest(...)["etapas"] == [3, 5]`.
  - `test_init_recusa_slug_invalido`: `"Casa Ação!"` e `"../fora"` levantam `ValueError`.
  - `test_init_nao_sobrescreve`: segundo `init_project` com o mesmo slug levanta `FileExistsError` e não altera o manifesto.
  - `test_missing_inputs_lista_arquivos`: com projeto vazio, `missing_inputs(p, 3) == ["01-planta/planta.json"]`.
  - `test_run_stage_sem_entrada_fica_bloqueada`: `run_stages(p, [3], {3: runner})` devolve `{3: "bloqueado"}`, `runner` não é chamado e o manifesto registra o bloqueio.
  - `test_run_stage_falha_registra_e_continua`: runner da etapa 1 levanta `RuntimeError`; etapa 2 ainda executa; status `{1: "falhou", 2: "feito"}`.
- [ ] **Step 2: Run** `cd skills/archpost-3d && python -m pytest tests/test_pipeline.py -v`. Expected: FAIL (módulo inexistente).
- [ ] **Step 3: Implement** `pipeline.py` com a assinatura acima. Slug válido: `^[a-z0-9][a-z0-9-]{0,63}$`. Manifesto escrito de forma atômica (arquivo temporário + `os.replace`). Mensagem de bloqueio em português listando os arquivos faltantes.
- [ ] **Step 4: Run** os testes. Expected: PASS.
- [ ] **Step 5: Commit** `git add skills/archpost-3d .gitignore && git commit -m "feat: núcleo do pipeline 3D"`.

---

### Task 2: Localização do Blender (`blender_path.py`)

**Files:**
- Create: `skills/archpost-3d/scripts/blender_path.py`
- Create: `skills/archpost-3d/tests/test_blender_path.py`
- Modify: `.gitignore` (adicionar `caminho-blender.txt` e `blender-portatil/`)

**Interfaces:**
- Produces: `find_blender(base: Path, env: Mapping[str, str], which: Callable[[str], Optional[str]]) -> Path` — levanta `BlenderNaoEncontrado(RuntimeError)` com instrução em português. Ordem (a mesma do `Renderizar.ps1` do Codex): variável `ARCHPOST_BLENDER`, `base/blender-portatil/blender.exe`, `which("blender")`, primeira linha de `base/caminho-blender.txt`. Valida que o arquivo existe.

- [ ] **Step 1: Write the failing tests:** `test_prefere_variavel_de_ambiente`, `test_usa_portatil_da_pasta`, `test_le_caminho_blender_txt_com_aspas`, `test_erro_claro_quando_nao_acha` (a mensagem cita `caminho-blender.txt`).
- [ ] **Step 2: Run** `python -m pytest tests/test_blender_path.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** `find_blender` com a ordem acima.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** `feat: localizar blender.exe`.

---

### Task 3: Planta (etapa 01, `planta.py`)

**Files:**
- Create: `skills/archpost-3d/scripts/planta.py`
- Create: `skills/archpost-3d/tests/test_planta.py`

**Interfaces:**
- Consumes: `brief.json` com `lote: {largura_m, comprimento_m}` e `ambientes: [{nome, x_m, y_m, largura_m, comprimento_m}]`.
- Produces:
  - `validar_ambientes(lote: dict, ambientes: list[dict]) -> None` — `ValueError` que cita os nomes dos ambientes que se sobrepõem ou saem do lote.
  - `desenhar_planta(brief: dict, destino: Path) -> dict` — grava `planta.json` (ambientes com área em m²) e `planta.png` (1080×1350, paleta do preset Vinco, cotas em metros com uma casa decimal) em `destino`; devolve o conteúdo de `planta.json`.
  - `run(project: Path) -> None` — runner da etapa para `pipeline.run_stages`.

- [ ] **Step 1: Write the failing tests:** `test_area_calculada` (sala 4,0 × 3,0 → `area_m2 == 12.0`); `test_sobreposicao_cita_nomes` (`pytest.raises(ValueError, match="Sala.*Cozinha")`); `test_fora_do_lote`; `test_png_1080x1350` (abre com Pillow e confere tamanho e que não é uma imagem de uma cor só).
- [ ] **Step 2: Run** `python -m pytest tests/test_planta.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** com Pillow, desenho determinístico (retângulos, rótulos e cotas), reaproveitando as fontes padrão do `render.py` quando possível.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** `feat: etapa de planta`.

---

### Task 4: Modelo 3D (etapa 03, geometria + script Blender)

**Files:**
- Create: `skills/archpost-3d/scripts/elementos.py` (geometria pura, sem `bpy`)
- Create: `skills/archpost-3d/scripts/blender/build_model.py` (usa `bpy`, roda dentro do Blender)
- Create: `skills/archpost-3d/scripts/modelo.py` (runner: chama o Blender por subprocesso)
- Create: `skills/archpost-3d/tests/test_elementos.py`, `tests/test_modelo.py`

**Interfaces:**
- Consumes: `01-planta/planta.json`; `find_blender` (Task 2).
- Produces:
  - Em `elementos.py`, cada função devolve `Malha = tuple[list[tuple[float, float, float]], list[tuple[int, ...]]]` em metros, Z para cima: `parede(x, y, comprimento, altura, espessura=0.2)`, `platibanda(comprimento, altura=0.6, ...)`, `coluna(altura, diametro=0.3)`, `balaustre(altura=0.8)`, `frontao(largura, altura)`, `janela_vao(largura, altura)`. Biblioteca greco-goiana: platibanda, colunas, frontão, balaústres.
  - `montar_casa(planta: dict) -> list[tuple[str, Malha]]` — nome do objeto e malha por parede, piso, cobertura e ornamentos.
  - `modelo.run(project: Path) -> None` — grava `03-modelo/modelo.blend`, `.glb` e `.dae` com unidade de 1 m e eixo Z para cima.

- [ ] **Step 1: Write the failing tests:** `test_parede_dimensoes` (caixa envolvente de `parede(0,0,4,2.8)` mede 4 × 0,2 × 2,8); `test_coluna_altura`; `test_montar_casa_tem_piso_parede_e_platibanda`; `test_malhas_sem_indices_invalidos` (todo índice de face existe nos vértices); `test_run_sem_blender_levanta_erro_claro` (usa `find_blender` falho; a mensagem cita `caminho-blender.txt`).
- [ ] **Step 2: Run** `python -m pytest tests/test_elementos.py tests/test_modelo.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** `elementos.py` e `montar_casa` em Python puro. `build_model.py` lê a planta, cria um objeto por malha, aplica materiais Principled (reboco marfim, madeira, vidro) e exporta com `bpy.ops.export_scene.gltf` e `bpy.ops.wm.collada_export`. Base: `casa-patio-demo.py` e `render-vinco-editorial.py` do Codex em `Documents/Codex/2026-12-08/new-chat-4/work`, generalizados para ler a planta.
- [ ] **Step 4: Run** os testes. Expected: PASS.
- [ ] **Step 5: Verify manual no Windows** (fora do pytest): `python scripts/pipeline.py run casa-teste --etapas 3` gera os três arquivos e o `.dae` abre no SketchUp. Registrar o resultado.
- [ ] **Step 6: Commit** `feat: modelo 3D greco-goiano parametrizado`.

---

### Task 5: Componentes do 3D Warehouse (etapa 04)

**Files:**
- Create: `skills/archpost-3d/scripts/componentes.py`
- Create: `skills/archpost-3d/scripts/blender/import_component.py`
- Create: `skills/archpost-3d/tests/test_componentes.py`
- Create: `skills/archpost-3d/references/etapas/04-componentes.md`

**Interfaces:**
- Produces:
  - `validar_escolhidos(dados: list[dict]) -> None` — cada item precisa de `nome`, `url`, `autor`, `licenca`, `arquivo` (.dae ou .glb) e `altura_esperada_m`; `ValueError` cita o item e o campo que falta.
  - `checar_escala(altura_medida_m: float, altura_esperada_m: float, tolerancia: float = 0.25) -> bool`.
  - `run(project: Path) -> None` — importa cada componente no `.blend` com `import_component.py`, mede a altura, recusa os que falham em `checar_escala` e grava `04-componentes/escolhidos.json` e `modelo-componentes.blend`.
- O arquivo `.md` descreve o fluxo assistido: o agente abre o 3D Warehouse no navegador, apresenta de 3 a 5 candidatos com link, autor e licença, **espera o usuário escolher e autorizar o download**, e só então grava o item em `escolhidos.json`. Sem escolha, a etapa é pulada e o modelo segue sem componentes.

- [ ] **Step 1: Write the failing tests:** `test_item_sem_licenca_recusado` (`match="licenca"`); `test_item_sem_url_recusado`; `test_escala_dentro_da_tolerancia` (1,0 m medido vs 0,9 esperado → `True`); `test_escala_em_polegadas_reprovada` (2,54 vs 1,0 → `False`).
- [ ] **Step 2: Run** `python -m pytest tests/test_componentes.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** as funções acima e `import_component.py` (importa DAE/GLB, aplica unidade, devolve a altura da caixa envolvente em JSON no stdout).
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** `feat: componentes do 3D Warehouse com licença registrada`.

---

### Task 6: Câmeras e render (etapas 05 e 06)

**Files:**
- Create: `skills/archpost-3d/scripts/blender/render_optix.py` (generaliza o do Codex)
- Create: `skills/archpost-3d/scripts/cameras.py`
- Create: `skills/archpost-3d/tests/test_cameras.py`

**Interfaces:**
- Produces:
  - `validar_cameras(dados: list[dict]) -> None` — cada câmera tem `nome` (único, slug), `posicao: [x,y,z]`, `alvo: [x,y,z]`, `lente_mm: float` entre 18 e 85.
  - `cameras.run_cameras(project: Path) -> None` (etapa 05) — cria `cameras.json` padrão se não existir (fachada, varanda, sala) e renderiza prévias com 16 amostras em `05-cameras/previa-<nome>.png`.
  - `cameras.run_render(project: Path, amostras: int = 100) -> None` (etapa 06) — um PNG 1080×1350 por câmera em `06-render/<nome>.png` e `render.json` com GPU, amostras e tempo.
  - `render_optix.py`: aceita `-- <saida.png> <amostras> <camera>`; erro explícito se não houver GPU OptiX, mantendo a escrita via arquivo temporário do original.

- [ ] **Step 1: Write the failing tests:** `test_camera_nome_repetido_recusado`; `test_lente_fora_da_faixa`; `test_cameras_padrao_validas`.
- [ ] **Step 2: Run** `python -m pytest tests/test_cameras.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** os validadores e os runners (subprocesso do Blender via `find_blender`, mensagens em português, código de saída diferente de zero vira `RuntimeError`).
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Verify manual no Windows:** `python scripts/pipeline.py run casa-teste --etapas 5,6`. Os PNGs têm 1080×1350 e o `render.json` indica a RTX.
- [ ] **Step 6: Commit** `feat: câmeras e render Cycles OptiX`.

---

### Task 7: Acabamento com IA e verificação de fidelidade (etapa 07)

**Files:**
- Create: `skills/archpost-3d/scripts/acabamento.py`
- Create: `skills/archpost-3d/tests/test_acabamento.py`
- Create: `skills/archpost-3d/references/etapas/07-acabamento.md`

**Interfaces:**
- Produces:
  - `gerar_prompt(brief: dict, camera: str) -> str` — texto baseado em `prompt-acabamento.md` do Codex (preservar ponto de vista, vãos, marcenaria, circulação; sem texto na imagem; 4:5).
  - `comparar_geometria(render: Path, ia: Path, limite: float = 0.12) -> dict` — redimensiona a imagem de IA para o tamanho do render, calcula bordas (filtro `FIND_EDGES` do Pillow) e devolve `{"diferenca": float, "aprovado": bool}`. `aprovado` é `diferenca <= limite`.
  - `run(project: Path) -> None` — grava `prompt.md` por câmera e, se houver imagens de IA em `07-acabamento/ia/`, grava `verificacao.json`. Sem imagens de IA, para na entrega do prompt (status `feito`, com a nota "aguardando imagem de IA").

- [ ] **Step 1: Write the failing tests:** `test_prompt_preserva_vaos` (contém "vãos" e "ponto de vista"); `test_imagem_igual_aprovada` (`diferenca < 0.01`); `test_parede_deslocada_reprovada` (cria duas imagens sintéticas com um retângulo deslocado 120 px; `aprovado is False`); `test_run_sem_ia_entrega_prompt`.
- [ ] **Step 2: Run** `python -m pytest tests/test_acabamento.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement.** A métrica é a fração de pixels de borda do render que não têm borda de IA a até 6 px de distância.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** `feat: acabamento por IA com verificação de geometria`.

---

### Task 8: Conteúdo e Canva (etapas 08 e 09)

**Files:**
- Create: `skills/archpost-3d/scripts/conteudo.py`
- Create: `skills/archpost-3d/tests/test_conteudo.py`

**Interfaces:**
- Consumes: `02-composicao/storyboard.json` (`slides: [{titulo, texto, imagem, alt}]`), PNGs de `06-render/` ou `07-acabamento/ia/`, o preset `vinco-archpost-preset.json` quando existir, e `skills/archpost/scripts/render.py` e `export_canva.mjs`.
- Produces:
  - `montar_composicao(storyboard: dict, preset: dict) -> dict` — JSON no formato do renderizador local (`format`, `size`, `slides[].layers`), capa com a foto em sangria e rodapé `vinco.arquitetura` à esquerda e "estudo conceitual" à direita quando a imagem vier de render.
  - `run(project: Path) -> None` — grava `08-conteudo/composicao.json`, roda `render.py` (PNGs e prévia), `export_canva.mjs` (PPTX) e cria `legenda.md`.

- [ ] **Step 1: Write the failing tests:** `test_capa_tem_foto_em_sangria` (primeira camada é `image` com `box == [0,0,1080,1350]`); `test_rodape_estudo_conceitual`; `test_run_gera_pngs` (usa o exemplo de `examples/composition.json` como base e confere que `slides/01.png` existe e mede 1080×1350).
- [ ] **Step 2: Run** `python -m pytest tests/test_conteudo.py -v`. Expected: FAIL.
- [ ] **Step 3: Implement** `montar_composicao` e `run`.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit** `feat: conteúdo do carrossel a partir dos renders`.

---

### Task 9: Skill, documentação e empacotamento

**Files:**
- Create: `skills/archpost-3d/SKILL.md`, `skills/archpost-3d/agents/openai.yaml`, `skills/archpost-3d/requirements.txt`
- Create: `skills/archpost-3d/references/etapas/00-brief.md`, `01-planta.md`, `02-composicao.md`, `03-modelo.md`, `05-cameras.md`, `06-render.md`, `08-conteudo.md`, `09-canva.md`
- Modify: `README.md` (instalação da skill 3D, escolha de etapas, o que roda no navegador)
- Modify: `skills/archpost/SKILL.md` (aponta para `archpost-3d` quando o pedido envolve modelo ou render)

**Interfaces:**
- `SKILL.md` descreve: como o agente pergunta quais etapas rodar; como cria o projeto com `pipeline.py init`; ordem e entradas por etapa; que as etapas 00, 02 e 09 são feitas pelo agente; detecção de ambiente (sem Blender, só etapas 00, 02, 08, 09 e `pipeline.py status`); regra de "estudo conceitual"; autorização antes de baixar do 3D Warehouse.

- [ ] **Step 1: Write a smoke test** em `tests/test_skill.py`: o front matter do `SKILL.md` tem `name: archpost-3d` e `description`; todo arquivo `references/etapas/*.md` citado no `SKILL.md` existe.
- [ ] **Step 2: Run** `python -m pytest tests/test_skill.py -v`. Expected: FAIL.
- [ ] **Step 3: Write** os documentos acima, curtos (uma página cada).
- [ ] **Step 4: Run** `python -m pytest skills/archpost-3d/tests -v`. Expected: todos PASS.
- [ ] **Step 5: Verify o ZIP:** `git archive --format=zip --output=/tmp/archpost-3d.zip HEAD:skills archpost-3d` e conferir `archpost-3d/SKILL.md` na raiz do pacote.
- [ ] **Step 6: Commit** `docs: skill archpost-3d`.

---

### Task 10: Marco — casa greco-goiana de ponta a ponta (Windows, Claude Code)

**Files:**
- Create: `projetos/casa-greco-goiana-01/` (não versionado)
- Create: `docs/superpowers/plans/marco-casa-greco-goiana.md` (relatório do que rodou e do que falhou)

- [ ] **Step 1:** No Windows, com o Claude Code na pasta do repositório: `python skills/archpost-3d/scripts/pipeline.py init casa-greco-goiana-01`.
- [ ] **Step 2:** Preencher o `brief.json` (lote 12 × 30 m, 3 ambientes, estilo greco-goiano) e rodar as etapas 1, 3, 5 e 6. Expected: planta, `.blend`/`.glb`/`.dae` e três PNGs.
- [ ] **Step 3:** Etapa 4 com ao menos dois móveis do 3D Warehouse escolhidos e autorizados pelo usuário. Expected: `escolhidos.json` com URL, autor e licença.
- [ ] **Step 4:** Etapas 8 e 9: carrossel de 5 slides e PPTX; importar no Canva e conferir fontes e recortes.
- [ ] **Step 5:** Rodar só as etapas 8 e 9 num projeto que já tenha PNGs prontos, para provar a execução parcial. Expected: sem tocar em Blender.
- [ ] **Step 6:** Abrir o ZIP no Claude no navegador e confirmar que a skill reconhece o ambiente sem Blender e oferece só as etapas disponíveis.
- [ ] **Step 7:** Escrever o relatório e commitar.

---

## Self-review

- **Cobertura da spec:** estrutura de pastas (Tasks 1, 9); escolha de etapas (Task 1); contrato por etapa (Tasks 1 e 9); planta (3); modelo e biblioteca greco-goiana (4); 3D Warehouse com licença e autorização (5); câmeras e render (6); acabamento opcional com verificação (7); conteúdo e Canva (8); três ambientes (Tasks 9 e 10); Blender só local (Tasks 2 e 6).
- **Consistência:** `Stage`, `find_blender`, `run(project: Path)` e os nomes de arquivos de entrada e saída são os mesmos em todas as tasks.
- **Fica para quem constrói:** formato exato dos campos adicionais do `brief.json`, parâmetros finos dos elementos e a lista de câmeras padrão.
