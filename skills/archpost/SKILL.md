---
name: archpost
description: Cria artes finais originais para Instagram sobre arquitetura e design de interiores a partir de um tema e de um perfil de referência informado ou predefinido. Use para carrosséis, infográficos, posts estáticos e Reels que precisam seguir a identidade visual de um perfil analisado.
---

# Archpost

Receba um tema e aceite uma URL ou @usuário do Instagram como referência opcional. Dê prioridade ao perfil informado no pedido. Se ele for omitido, use o campo `instagram` de [defaults.json](defaults.json), na mesma pasta deste arquivo. Se nenhum perfil puder ser resolvido, peça a URL ou o @usuário. Aplique as mesmas regras de evidência visual ao perfil padrão.

Aceite formato e quantidade como opcionais. Com tema e referência resolvidos, avance sem pedir decisões criativas de rotina. Use o idioma do usuário e o tom observado no perfil. Siga o formato e a quantidade pedidos. Se algum deles for omitido, escolha conforme conteúdo e histórico. Para tema didático em carrossel, comece com 5 a 7 slides quando a amostra não indicar outro ritmo. Use uma peça para post estático e trate a quantidade informada para Reel como número de cenas.

## 1. Analisar e guardar a referência

- Normalize o @usuário e procure antes um perfil de marca válido do mesmo identificador. Use o navegador disponível para abrir o perfil canônico do Instagram e examinar publicações acessíveis. Prefira carrosséis recentes e abra os slides internos visíveis; a grade e as legendas isoladas não sustentam conclusões sobre a narrativa.
- Registre somente observações atribuíveis aos posts, slides ou capturas realmente vistos. Examine paleta, tipografia e hierarquia, grade, respiro, alinhamento, estilo fotográfico e arquitetônico, proporção de texto/imagem, grafismos, linguagem, público provável, posicionamento e estrutura narrativa.
- Se o Instagram bloquear o acesso ou o material visual novo for insuficiente, peça screenshots ou imagens, idealmente a grade, 2–3 capas e slides internos com legenda quando disponível. Se já houver material verificável suficiente para o pedido, use-o e informe a limitação do histórico. Com acesso insuficiente e sem dados verificáveis, aguarde as imagens antes de produzir uma peça atribuída ao perfil.
- Salve ou atualize um `brand-profile.json` por perfil em um local persistente autorizado, fora da pasta da skill. Use o esquema e as regras de cobertura em [referência de marca](references/brand-profile.md). Reaproveite o perfil válido em outras postagens e conserve registros de evidência quando atualizar.
- Para repetir o visual de uma série, carregue seu preset de marca e siga [estilo e reprodução](references/style-reproduction.md). Reutilize o encerramento aprovado, com foto e texto adaptados ao tema.

## 2. Planejar

- Pesquise as afirmações técnicas do tema com fontes adequadas ao contexto geográfico. Priorize instituições oficiais, normas aplicáveis, estudos e documentação técnica primária. Anote qual afirmação cada fonte sustenta. Diferencie princípios de projeto, orientações gerais, requisitos locais e medidas de um projeto específico.
- Compare tema, ângulo e recomendações com o histórico que efetivamente pôde ver. Prefira um novo recorte quando encontrar sobreposição e registre a limitação de histórico quando houver.
- Monte o storyboard com objetivo, ideia, texto final, visual, texto alternativo e fonte relevante por slide/cena. Use a narrativa do perfil para encadear abertura, desenvolvimento e fechamento. Escolha um CTA que faça sentido para a postagem.

## 3. Selecionar recursos disponíveis

- Verifique o catálogo atual, os arquivos de skill quando acessíveis e os conectores ativos. Confirme nome, capacidade, dependências e permissões antes de executar. Consulte a rota por formato e os fallbacks em [produção e entrega](references/production.md). Use apenas os recursos pertinentes.
- Priorize a geração nativa de imagens para fotos, renders e ilustrações. Inspecione os recursos efetivamente instalados antes de recorrer a bibliotecas externas. Use a composição local quando faltarem as skills opcionais, aproveitando o [renderizador incluído](references/local-renderer.md) quando adequado.
- Se o pedido envolver planta, modelo 3D, componentes do 3D Warehouse ou renders no Blender, use a skill `archpost-3d` (pasta irmã) para essas etapas e volte aqui para o conteúdo e o Canva.
- Se o usuário trouxer fotos, SketchUp, AutoCAD ou LayOut, ou pedir um arquivo para editar no Canva, siga [projetos de arquitetura e Canva](references/project-and-canva.md). Mantenha as fontes editáveis do projeto e do post vinculadas pelo render da revisão correta.

## 4. Produzir

- Transforme as evidências de marca em decisões de arte e use-as ao compor. Preserve o ritmo visual, a densidade e a hierarquia sem reaproveitar peças, logos, projetos ou fotografias de terceiros sem permissão.
- Salve o texto completo de cada prompt antes de gerar e guarde os arquivos originais. Quando possível, gere fotos/renders sem lettering e aplique as camadas de texto, formas e rótulos no arquivo editável. Desenhe diagramas, números e plantas esquemáticas com ferramentas determinísticas quando a informação precisar ser exata.
- Em renders conceituais, mantenha materiais, iluminação, escala, circulação e continuidade arquitetônica coerentes. Identifique imagens conceituais quando possam ser confundidas com fotos de um projeto ou com uma simulação validada.

## 5. Revisar e entregar

- Abra todos os slides exportados individualmente e confira a sequência na prévia. Compare com a referência observada; revise leitura em tamanho de celular, ortografia, precisão técnica, contraste, coerência, artefatos, sobreposições e cortes. Corrija e reexporte. Para Reels, confira também duração, zonas seguras e reprodução do vídeo.
- Entregue as artes finais com arquivos individuais, prévia, originais, editáveis possíveis, legenda, CTA, hashtags pertinentes, fontes e prompts, conforme [produção e entrega](references/production.md). A revisão exige abrir os arquivos produzidos. Storyboard e sugestões servem de apoio à produção.
- Mantenha o trabalho privado no destino solicitado ou padrão. Exija autorização específica antes de usar APIs pagas. A etapa de entrega encerra o fluxo; mantenha publicação, agendamento e uploads para redes sociais fora da execução.
