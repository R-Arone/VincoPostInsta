# Produção e entrega

## Seleção por capacidade

| Necessidade | Procure no catálogo atual | Caminho local ou equivalente |
|---|---|---|
| Fotos, renders, materiais | `imagegen` nativo ou a ferramenta de imagem integrada | Use arquivos autorizados fornecidos pelo usuário se estiverem adequados. Se não houver gerador e forem indispensáveis fotos inéditas, comunique o bloqueio. Componha peças gráficas quando bastarem para a intenção. |
| Composição editorial | `canvas-design` ou composição editável no Canva conectado | Renderizador da skill, HTML/CSS com exportação, ou outra ferramenta local disponível |
| Carrossel | Procure `instagram-carousel` e aliases reais como `instagram-carousel-skill` | Use o renderizador da skill. Se um exportador entregar JPEG, escolha PNG nativo quando houver ou converta para PNG e registre a origem. |
| Diagramas e infográficos | `baoyu-infographic`, especialmente para ilustração conceitual | Trace diagramas e labels com primitivas, camadas de texto ou outra ferramenta determinística quando a precisão importar |
| Sequência ilustrada | `baoyu-xhs-images`, quando uma série de cartões ilustrados condizer com a marca | Geração nativa com direção de arte e referências consistentes, composição de texto posterior |
| Capa | `baoyu-cover-image` ou gerador nativo | Gere a imagem sem texto; sobreponha o título com as fontes e margens do projeto |
| Reel | `remotion-best-practices`, `remotion-create`, `remotion-render` ou os nomes disponíveis; confirme que o runtime está operacional | Monte cenas PNG em 9:16 e renderize com FFmpeg ou OpenCV local, conforme [renderizador](local-renderer.md). |
| Versão editável no Canva | Conector Canva ativo com criação/editabilidade verificadas | Guarde a composição por camadas, os assets originais e o renderizador/script usado. |

A tabela é um mapa de capacidades, não uma lista de pré-requisitos. Leia as instruções da skill selecionada e confirme seu backend antes de executar. Evite caminhos que tentem configurar uma API paga, conectar uma conta, hospedar, fazer upload para terceiros ou publicar como efeito colateral. Em ferramentas com variantes de postagem, escolha a geração/exportação local. Se a versão do Canva for criada em um espaço já conectado e autorizada pelo pedido, mantenha acesso privado e entregue o link editável.

## Formato e revisão

- Carrossel, infográfico em slides e post estático: exporte preferencialmente em 1080 × 1350, PNG, com proporção uniforme. Use outra proporção apenas se pedida ou sustentada pela referência. Faça inspeção individual e confira a prévia reduzida.
- Reel: exporte de preferência MP4 H.264 em 1080 × 1920, com capa PNG e keyframes/peças individuais. Mantenha títulos e legendas afastados das áreas de controles, especialmente do lado direito e da base. Para narração, confira sincronia e entregue legendas editáveis quando houver. Escolha duração de leitura de acordo com a densidade e verifique reprodução e duração efetivas. Se faltar suporte de vídeo, mantenha os assets e informe que o vídeo não foi exportado.
- Verifique no arquivo final palavras acentuadas, linhas cortadas, transparência residual, cor e resolução. Confirme que a âncora visual e as margens funcionam em sequência. Para renders de um mesmo imóvel, compare esquadrias, mobiliário, acabamentos e iluminação entre vistas. Em diagramas, regule o valor informativo por elemento; cite a fonte e indique quando o esquema não tem escala.

## Entregáveis

No destino de trabalho autorizado, use nomes claros e preserve links utilizáveis. Uma organização possível é:

```text
slug-do-post/
  slides/01.png ...
  preview.png
  reel.mp4 e cover.png        # para Reel
  editavel/                   # composição e assets necessários para reexportar
  originais/                  # arquivos de imagem gerados, sem alteração
  prompts/                    # prompt efetivamente usado por derivação
  brand-profile.json          # retrato de marca aplicado na produção
  publicacao.md
```

Em `publicacao.md`, inclua legenda, CTA, hashtags relevantes, texto alternativo por peça e fontes com URLs e afirmações sustentadas. Registre quais imagens são conceituais, quando aplicável. Entregue os PNGs individuais, prévia e originais, mais o arquivo editável quando o meio permitir. Quando usar o renderizador local, inclua o JSON editável, os assets e a cópia do renderizador necessários para reexportar. Utilize destino persistente disponível quando o usuário não tiver especificado outro. Faça a entrega da arte, da legenda e dos materiais para edição sem publicar ou agendar.
