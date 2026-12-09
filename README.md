# VincoPostInsta

A **Archpost** é uma skill para planejar e produzir conteúdo de arquitetura e interiores para Instagram. Ela transforma um tema, um perfil de referência e imagens de projeto em carrosséis, infográficos, posts estáticos ou Reels. O fluxo inclui legenda, textos alternativos, prévia e composição editável.

## Instalação

### Codex

Copie a pasta inteira `skills/archpost` para `~/.agents/skills/archpost` para usar em qualquer projeto, ou para `.agents/skills/archpost` dentro de um projeto. Invoque com `$archpost`.

### Claude Code

Copie a pasta inteira `skills/archpost` para `~/.claude/skills/archpost` ou para `.claude/skills/archpost` no projeto. Invoque com `/archpost`.

### Claude no navegador

Coloque a pasta `skills/archpost` num ZIP, com `archpost/SKILL.md` na raiz do pacote. Se você clonou o repositório com Git, execute na raiz para empacotar a versão do último commit:

```sh
git archive --format=zip --output=archpost-claude.zip HEAD:skills archpost
```

Se baixou o código com **Code → Download ZIP** no GitHub, extraia o download e compacte só a pasta `skills/archpost`, preservando a pasta `archpost` no ZIP.

No Claude, habilite a execução de código e criação de arquivos e use **Customize → Skills** para enviar o ZIP. A Anthropic documenta suporte a skills no plano Free e nos planos pagos, sujeito às configurações da conta. Para scripts ou integrações que precisem de ferramentas locais, prefira o Claude Code.

- [Skills no Codex](https://learn.chatgpt.com/docs/build-skills)
- [Skills no Claude Code](https://code.claude.com/docs/en/skills)
- [Skills no Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Instagram de referência

Esta versão usa [@vinco.arquitetura](https://www.instagram.com/vinco.arquitetura/) quando o pedido vem só com o tema. A URL está em [`defaults.json`](skills/archpost/defaults.json) e acompanha a pasta da skill nas instalações por cópia e por ZIP. Para trocar a referência em um pedido, informe outro perfil. Para trocar o padrão da sua instalação, edite o campo `instagram` no arquivo em sua cópia.

A URL serve para consultar o perfil público. Se o Instagram bloquear o acesso, envie capturas da grade, capas e slides internos. Para reutilizar o encerramento da marca, anexe o slide aprovado ou disponibilize seu preset privado no projeto.

## Exemplos de pedidos

Os exemplos usam `$archpost` no Codex. No Claude Code, use `/archpost`. No Claude no navegador, escreva “Use a Archpost” com a skill habilitada.

**Só o tema**

> $archpost Faça uma postagem sobre como usar luz indireta na sala.

**Fotos de um projeto**

> $archpost Faça um carrossel de cinco slides sobre como deixar esta sala mais aconchegante com madeira e luz difusa. Use as fotos anexadas e preserve a posição das portas, janelas e marcenaria. Entregue PNGs 1080 × 1350, legenda e PPTX editável para o Canva.

**Planta e imagem do mesmo ambiente**

> $archpost Crie um carrossel para explicar a circulação nesta sala de estar. Use a vista do SketchUp na capa e a planta do LayOut num slide com setas. Preserve os vãos e use só as medidas confirmadas na prancha. Feche com o slide de assinatura que anexei.

**Outro perfil em um pedido**

> $archpost Use o Instagram @outro.perfil como referência para um post estático sobre materiais de fácil manutenção em cozinhas.

## Como escrever o pedido

- Diga o que a pessoa deve entender ao passar pelo post. “Como iluminar uma sala pequena para leitura e TV” dá um recorte mais claro que “iluminação”.
- Indique o que deve ser preservado no projeto, como planta, vãos, medidas, câmera e marcenaria, e o que pode variar, como tecidos, luminárias e objetos. Separe as fotos do ambiente das imagens de inspiração.
- Anexe vistas com nomes claros e o encerramento aprovado quando quiser reaproveitá-lo. Se houver revisão de projeto, diga qual arquivo vale.
- Peça o PPTX com fotografia, títulos e formas em elementos separados se quiser editar a composição no Canva. Pode deixar formato e quantidade em aberto para a skill escolher.

## Do SketchUp ao Canva

1. **Modele e salve uma vista.** No SketchUp, use um modelo existente ou crie uma sala simples de 4 × 3 m com duas paredes, uma janela e um sofá. Salve o `.skp` e enquadre o ambiente em perspectiva. No SketchUp para desktop, use **Arquivo → Exportar → Gráfico 2D** e salve `sala-perspectiva.png`. [Exportação de imagens no SketchUp](https://help.sketchup.com/pt-br/sketchup/importing-and-exporting-image-files)
2. **Inclua a planta se ela ajudar a explicar a proposta.** No LayOut, abra a prancha que usa a revisão correta do modelo e exporte a página em PNG ou PDF. Dê um nome claro ao arquivo, como `sala-planta.pdf`. [Exportação no LayOut](https://help.sketchup.com/pt-br/layout/exporting-or-printing-your-layout-document)
3. **Anexe a vista e peça o post.** Junte a prancha e fotos do ambiente, se tiver. Use o pedido abaixo. Quando pedir um render conceitual, confira se a IA preservou os vãos e as proporções ao comparar o resultado com a vista exportada.
4. **Importe e edite.** No Canva para desktop, importe o PPTX pela tela inicial. Abra o design importado, troque um título e substitua uma foto. Confira fontes, quebras de linha, recortes e proporção das páginas antes de exportar. A edição da geometria é feita no SketchUp. Após alterá-la, exporte outra vista e substitua a imagem no Canva. [Importação de PowerPoint no Canva](https://www.canva.com/pt_br/help/powerpoint-import/)

> $archpost Use a vista `sala-perspectiva.png` como base para um carrossel de três slides sobre como aquecer a sala com luz indireta. Preserve paredes, janela, posição do sofá e ponto de vista. Use a vista original e uma versão conceitual com a iluminação proposta, se houver um gerador de imagens disponível. Siga o perfil padrão e entregue PNGs, legenda e PPTX para o Canva com texto e fotos em elementos separados.

Para experimentar só a edição no Canva, gere o PPTX da composição de exemplo conforme o [teste local](#teste-local).

## Pipeline 3D (Archpost 3D)

A skill [`skills/archpost-3d`](skills/archpost-3d/) leva um projeto novo do briefing até o carrossel, em etapas que rodam juntas ou separadas: planta, modelo 3D no Blender, componentes do 3D Warehouse, câmeras, render Cycles/OptiX, acabamento por IA opcional, conteúdo e Canva. Cada etapa grava arquivos editáveis em `projetos/<nome>/NN-etapa/`.

```sh
python skills/archpost-3d/scripts/pipeline.py init casa-01 --etapas 1,3,5,6
python skills/archpost-3d/scripts/pipeline.py run casa-01 --etapas 1,3,5,6
python skills/archpost-3d/scripts/pipeline.py status casa-01
```

| Onde | O que roda |
|---|---|
| Claude Code ou Codex no Windows, com Blender 4.2 e GPU NVIDIA | Todas as etapas. Informe o `blender.exe` em `skills/archpost-3d/caminho-blender.txt` ou na variável `ARCHPOST_BLENDER`. |
| Claude no navegador | Etapas 00, 01, 02, 08 e 09, a partir de renders que você anexar. Empacote com `git archive --format=zip --output=archpost-3d-claude.zip HEAD:skills archpost-3d`. |

O 3D Warehouse não tem API pública: a busca é assistida e cada download precisa da sua autorização. Veja o [design](docs/superpowers/specs/2026-12-09-pipeline-3d-archpost-design.md) e o [plano](docs/superpowers/plans/2026-12-09-pipeline-3d-archpost.md). Testes: `python -m pytest skills/archpost-3d/tests`.

## Como atualizar a instalação

Um push coloca a versão nova no GitHub. A atualização de quem usa a skill depende de como instalou:

| Instalação | Como receber uma versão nova |
|---|---|
| Cópia local no Codex ou Claude Code | Rode `git pull --ff-only` no clone e copie outra vez a pasta `skills/archpost` para o local da instalação. Se o local de instalação já aponta para essa pasta no clone por um link, basta atualizar o clone. |
| ZIP enviado ao Claude no navegador | Baixe ou puxe o código atualizado, gere outro ZIP e atualize a skill em **Customize → Skills**. |
| Compartilhamento nativo do Claude Team ou Enterprise | Atualize a skill dentro do Claude. As pessoas com quem ela foi compartilhada recebem essa versão no próximo uso. |

[Locais de instalação no Claude Code](https://code.claude.com/docs/en/skills) · [Envio e compartilhamento de skills no Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Ferramentas e limites

A pasta da Archpost inclui os scripts locais de exportação, um preset editorial genérico e instruções para escolher ferramentas conforme o pedido. Instale as skills opcionais separadamente e autorize as conexões na conta e no assistente em que vai usá-las.

| Etapa | Recursos |
|---|---|
| Roteiro, legenda e estilo | Funciona a partir da skill e de referências acessíveis no assistente. |
| Fotos e renders | Use o gerador nativo quando disponível, como ImageGen no ChatGPT, ou forneça fotos autorizadas e renders exportados. No Claude, a geração de novas imagens depende de um gerador disponível no ambiente. |
| Composição e carrossel | Se instaladas, use [Canvas Design](https://github.com/anthropics/skills/tree/main/skills/canvas-design) ou [Instagram Carousel](https://github.com/social-media-skills/instagram-carousel-skill). O renderizador local também exporta PNGs. |
| Infográficos, séries e capas | Use, quando adequadas e instaladas, [Baoyu Infographic](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-infographic), [Baoyu XHS Images](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-xhs-images) e [Baoyu Cover Image](https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-cover-image). |
| Reels | Use [Remotion](https://github.com/remotion-dev/skills) quando instalado e operacional, ou FFmpeg/OpenCV para o caminho local. |
| SketchUp, LayOut e AutoCAD | Use vistas PNG do SketchUp, PNGs/PDFs do LayOut e desenhos do AutoCAD em formato que o ambiente consiga abrir. Os exemplos Ruby de exportação exigem o aplicativo compatível. |
| Canva | Para edição direta, conecte a conta no assistente e dê acesso de edição. Para edição manual, importe o PPTX exportado no Canva. Confira fontes, recortes e quebras de linha após a importação. |
| Exportação local | PNG com Python 3.9+ e Pillow. Reels com FFmpeg ou OpenCV. PPTX com Node.js 20.9+ e as dependências do pacote da skill. |

Consulte [os fluxos de projeto](skills/archpost/references/project-and-canva.md), [as instruções de estilo](skills/archpost/references/style-reproduction.md) e [o formato da composição](skills/archpost/references/local-renderer.md).

## Teste local

A composição de exemplo usa formas e texto próprios. Execute a partir da raiz:

```sh
python -m pip install -r skills/archpost/requirements.txt
python skills/archpost/scripts/render.py examples/composition.json --out outputs/demo
```

Para obter um arquivo editável para o Canva:

```sh
npm install --prefix skills/archpost
node skills/archpost/scripts/export_canva.mjs examples/composition.json outputs/demo-editavel.pptx
```

Os scripts de exportação trabalham com arquivos locais. A composição JSON, as fotos originais e as caixas de texto ficam separadas.

## Estrutura

- [`skills/archpost/`](skills/archpost/) contém a skill, o preset genérico, as referências e os scripts.
- [`examples/`](examples/) contém uma composição demonstrativa.
- Mantenha fotos, pranchas, perfis de marca e resultados de clientes na pasta privada do projeto. Revise o diff antes de enviar materiais ao GitHub.

Os formatos e marcas citados identificam as ferramentas com que o fluxo pode trabalhar. A publicação de posts continua sob controle do usuário.
