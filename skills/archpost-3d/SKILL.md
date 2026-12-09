---
name: archpost-3d
description: Leva um projeto de casa do briefing à planta, modelo 3D no Blender, componentes do 3D Warehouse, renders e carrossel editável no Canva, em etapas que podem rodar juntas ou separadas. Use para criar conteúdo de arquitetura com modelo 3D no estilo do Instagram da Vinco.
---

# Archpost 3D

Pipeline em etapas para um projeto novo. Cada etapa lê arquivos e grava arquivos editáveis na pasta do projeto, então o usuário pode editar qualquer ponto e retomar dali. O conteúdo final (texto, estilo da Vinco, PPTX) usa a skill `archpost`, que fica na pasta irmã.

## Começar

1. Pergunte o que o usuário quer: o pipeline inteiro ou só algumas etapas. Exemplos: "só 3 a 6" (modelo e renders) ou "só 8 e 9" (já tenho as fotos).
2. Crie o projeto com `python scripts/pipeline.py init <slug> --etapas 1,3,5,6`. O slug usa minúsculas, números e hífen. O comando recusa um projeto que já existe.
3. Rode com `python scripts/pipeline.py run <slug> --etapas 3,5,6` e confira com `python scripts/pipeline.py status <slug>`. Uma etapa sem entrada fica `bloqueado` e o comando lista os arquivos que faltam.

## Etapas

| Etapa | Quem faz | Instrução |
|---|---|---|
| 00 briefing | agente | [00-brief](references/etapas/00-brief.md) |
| 01 planta | script | [01-planta](references/etapas/01-planta.md) |
| 02 composição | agente | [02-composicao](references/etapas/02-composicao.md) |
| 03 modelo 3D | script + Blender | [03-modelo](references/etapas/03-modelo.md) |
| 04 componentes | agente + usuário | [04-componentes](references/etapas/04-componentes.md) |
| 05 câmeras | script + Blender | [05-cameras](references/etapas/05-cameras.md) |
| 06 render | script + Blender | [06-render](references/etapas/06-render.md) |
| 07 acabamento | script (+ gerador de imagens) | [07-acabamento](references/etapas/07-acabamento.md) |
| 08 conteúdo | script | [08-conteudo](references/etapas/08-conteudo.md) |
| 09 Canva | agente | [09-canva](references/etapas/09-canva.md) |

Registre as etapas que o agente concluir com `python scripts/pipeline.py mark <slug> 2 feito`.

## Ambiente

- As etapas 03, 04, 05 e 06 precisam do Blender 4.2 no Windows com GPU NVIDIA (OptiX). Rode-as no Claude Code ou no Codex da máquina do usuário. O caminho do `blender.exe` vem da variável `ARCHPOST_BLENDER`, da pasta `blender-portatil` ou da primeira linha de `caminho-blender.txt` ao lado desta skill.
- Se o Blender não for encontrado, diga isso em uma frase e ofereça só as etapas 00, 01, 02, 08 e 09, que funcionam em qualquer lugar, inclusive no Claude do navegador. Ali, peça os PNGs renderizados e siga a partir da etapa 08.
- Não existe API pública do 3D Warehouse. A busca é assistida e cada download precisa de autorização do usuário (etapa 04).

## Regras

- Todo render é um estudo conceitual: o rodapé do slide diz "estudo conceitual", e a imagem nunca é apresentada como foto de obra real.
- O acabamento por IA não pode mover paredes nem vãos. A verificação da etapa 07 reprova a imagem se isso acontecer.
- Registre URL, autor e licença de cada modelo de terceiros. Sem esses dados, o componente é recusado.
- Fotos e dados de clientes ficam em `projetos/`, que o Git ignora. Publicar no Instagram continua com o usuário.
