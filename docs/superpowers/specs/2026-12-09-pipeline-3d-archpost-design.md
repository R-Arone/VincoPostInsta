# Pipeline 3D da Archpost: da planta ao carrossel no Canva

Data: 2026-12-09. Estado: **aguardando aprovação**.

## Intenção e porquê

O Rafael oferece projeto e construção de casas no estilo greco-goiano e quer atrair clientes pelo Instagram no estilo do @vinco.arquitetura. Hoje ele só tem a skill `archpost` (roteiro, PNG e PPTX para o Canva) e testes soltos do ChatGPT/Codex (casa-pátio, sala em nogueira, render com Blender + OptiX).

Ele quer que o agente crie o conteúdo e **todas as etapas intermediárias**, para poder editar qualquer uma: planta, composição, modelo 3D, componentes, ângulos, renders hiper-realistas e carrossel. Tem de servir para **projetos novos**, rodando o pipeline **inteiro ou só algumas etapas**, com Claude (Code e navegador) e com Codex.

## Metas

- Um projeto = uma pasta com subpastas numeradas por etapa. Cada etapa lê arquivos e grava arquivos editáveis.
- Rodar uma etapa isolada, desde que as entradas existam (podem ter sido feitas à mão ou por outra ferramenta).
- Funcionar em Claude Code (Windows, com a RTX dele), Codex e Claude no navegador (este só nas etapas sem Blender).
- Registrar a origem e as condições de uso de cada modelo do 3D Warehouse.

## Não-metas

- Publicar ou agendar no Instagram.
- Baixar do 3D Warehouse sem o Rafael escolher e autorizar cada download.
- Garantir hiper-realismo sem gerador de imagens. O Claude não tem um; o acabamento por IA fica opcional.

## Anti-metas (seria falha mesmo que "funcione")

- Acabamento por IA que muda vãos, paredes ou proporções sem avisar.
- Modelos de terceiros sem origem e licença registradas.
- Render conceitual apresentado como foto de obra real.

## Restrições

- O Blender 4.2 portátil e o `Renderizar.cmd` do Codex rodam só no Windows dele. A VM do Claude Desktop não executa `.exe`; quem executa é o Claude Code instalado no Windows.
- O 3D Warehouse não tem API pública e exige login. A seleção é assistida: o agente pesquisa no navegador, apresenta candidatos, o Rafael escolhe e autoriza o download.
- O Blender abre COLLADA (.dae) e glTF, mas não .skp. O caminho é SKP → DAE → Blender.
- Na nuvem do Claude, `blender.org` e o 3D Warehouse estão bloqueados. Só o `bpy` do PyPI funciona, em CPU.

## Abordagens consideradas

1. **Tudo no PC (Claude Code).** Renders com GPU e navegador para o 3D Warehouse. Só roda onde o Blender existe.
2. **Tudo na nuvem (`bpy` em CPU).** Roda em qualquer chat, mas lento, sem 3D Warehouse e com realismo menor.
3. **Híbrido (escolhida, proposta minha).** Fluxo principal no PC, com cada etapa gravando arquivos. O Claude no navegador pega dali e faz só as etapas de texto, composição e Canva.

## O design

**Pastas do projeto** (fora do Git; `projetos/` entra no `.gitignore`):

```
projetos/<slug>/
  pipeline.json          # etapas pedidas, status, caminhos de entrada e saída
  00-brief/              # tema, cliente, perfil, o que preservar
  01-planta/             # planta.json + planta.svg/png (desenhada por código, cotas exatas)
  02-composicao/         # storyboard, enquadramentos, texto por slide
  03-modelo/             # modelo.py -> modelo.blend, .glb, .dae (importa no SketchUp)
  04-componentes/        # candidatos.md, escolhidos.json (URL, autor, licença), arquivos importados
  05-cameras/            # lista de câmeras + prévias de baixa amostragem
  06-render/             # Cycles/OptiX, PNG 1080x1350 por câmera
  07-acabamento/         # opcional: prompt salvo + imagem de IA + verificação contra o render
  08-conteudo/           # composicao.json, PNGs, legenda, PPTX
  09-canva/              # link do design ou o PPTX para importar
```

**Escolha de etapas.** `pipeline.json` lista as etapas ativas. Exemplos: "só 03 a 06" (modelo e renders), "só 08 e 09" (já tenho as fotos). Se uma entrada faltar, o agente diz qual e pede.

**Contrato de cada etapa.** Cada uma tem uma instrução curta em `references/etapas/NN-nome.md` (entradas, saídas, critério de pronto) e, quando fizer sentido, um script determinístico. O agente decide e orquestra; os scripts geram planta, modelo, render e arquivos.

**Estrutura no repositório.**
- `skills/archpost/` continua a skill de conteúdo (etapas 00, 02, 08, 09). Roda em qualquer lugar.
- `skills/archpost-3d/` é nova (etapas 01, 03 a 07): scripts Blender (reaproveitando `render_optix.py` e os construtores do Codex), `pipeline.py` com `run --projeto X --etapas 3,5,6` e `status`, e as instruções de etapa.
- Caminho do Blender em um arquivo local ignorado pelo Git (`caminho-blender.txt`), com detecção automática do portátil.
- Mesma estrutura de skill para Claude Code (`/archpost`), Codex (`$archpost`) e ZIP no navegador. A skill 3D avisa claramente quando está num ambiente sem Blender.

**Acabamento hiper-realista (07).** Opcional. O padrão é o próprio render Cycles, com materiais e luz bem ajustados. Se houver gerador de imagens (ChatGPT ou outro), o agente salva o prompt, usa o render como referência e compara o resultado com o render para detectar mudança de geometria. Se não houver, a etapa para e entrega o prompt pronto.

## Decisões minhas (a confirmar)

- Manifesto em JSON e runner em Python.
- Ponto de partida: scripts do Codex em `Documents/Codex/2026-12-08/new-chat-4/work`, generalizados para receber parâmetros.
- Primeiro marco: uma casa greco-goiana de ponta a ponta, em cima da casa-pátio de demonstração.

## Fica para quem for construir

- Parametrização do modelo (como descrever uma casa nova em dados).
- Biblioteca de elementos greco-goianos (platibanda, colunas, frontão, balaústres).
- Formato exato do `pipeline.json`.

## Pergunta em aberto para o Rafael

Fotos ou referências de casas greco-goianas que ele considera boas, para calibrar o modelo e o estilo dos renders. Sem elas, vou me basear só no perfil da Vinco e em pesquisa.
