# Projetos de arquitetura e Canva

Use [produção e entrega](production.md) para o formato final. Quando houver material de projeto, escolha a origem de cada imagem antes de elaborar a composição do post.

| O que chega | Caminho |
|---|---|
| Fotos e referência visual | Mantenha as fotos originais e faça variações conceituais com a ferramenta nativa de imagem. Preserve perspectiva, posição de portas e janelas e os itens que o cliente quer manter. Se também pedirem um modelo 3D dimensionado, peça planta ou medidas e fotos de outros ângulos. |
| Modelo SketchUp (.skp) | Use câmeras e materiais do modelo e peça uma vista PNG se não houver acesso ao SketchUp. Use a vista como base para renderização convencional ou conceitual. Aplique as mudanças aceitas no modelo quando houver ferramenta compatível e versão confirmada. |
| AutoCAD (.dwg/.dxf) ou planta PDF | Use o desenho para preservar geometria, unidades e medidas. Quando precisar de modelo 3D, confirme as dimensões e confira a importação no SketchUp ou em outro editor com suporte presente. Use a planta PDF como referência visual quando a edição CAD estiver indisponível. |
| SketchUp LayOut (.layout) | Use as pranchas ligadas ao modelo para cotas, plantas e cortes. Exporte PNG ou PDF para ilustrar posts e mantenha o modelo e a prancha como fontes de edição técnica. |

Guarde modelos, desenhos, fotografias de entrada e renders com nomes que identifiquem a revisão e a câmera. Coloque legendas e arte gráfica no arquivo de publicação. Passe o render revisado para a mesma moldura quando o modelo mudar. Evite subir material de cliente em serviços externos quando a autorização ou conexão exigida estiver pendente.

Para ligar as saídas à produção, confira estes pré-requisitos:

- **Projeto** — SketchUp Desktop e LayOut compatíveis com os arquivos, modelo e referências da prancha, ambientes e câmeras do briefing. Use [exportação de vistas e pranchas](sketchup-layout.md) para obter PNG/PDF ou para testar os exemplos no Console Ruby do SketchUp. Se houver só fotos, registre o que deve permanecer e trate a saída como proposta visual.
- **Marca** — Perfil de referência com evidências, preset da série e, quando houver, tipografia e assets fornecidos com autorização. Use [estilo e reprodução](style-reproduction.md) para fixar o encerramento.
- **Canva** — Conta autorizada, permissão de edição no design e ID ou link do template se já existir. Confirme se o conector instalado pode enviar assets, duplicar/editar o design e devolver o link. Quando uma operação estiver indisponível, preserve a versão editável em PPTX.
- **Processamento local** — Python 3.9+ e Pillow para PNG. Para PPTX, Node.js e as dependências do pacote da skill. Reels dependem de um motor de vídeo disponível, conforme [produção e entrega](production.md).

## Edição no Canva

Se o Canva estiver conectado e o usuário solicitar um design nele, verifique as operações disponíveis. Entregue um link editável de acesso restrito e mantenha cada render como imagem independente das caixas de texto. Reutilize um modelo de marca quando o usuário fornecer um e a integração permitir.

Sem acesso ao Canva, exporte uma cópia PPTX importável para carrosséis ou posts. Quando usar o renderizador local, execute:

```text
node scripts/export_canva.mjs editavel/composicao.json post-editavel.pptx
```

O exportador usa Node.js, PptxGenJS e Sharp. Instale as dependências com `npm install` dentro da pasta da skill quando elas ainda não estiverem disponíveis. Ele aceita as famílias padrão da Archpost, fotos PNG/JPEG, caixas de texto, formas e linhas. Cada foto fica como um objeto substituível no PPTX, com o recorte já aplicado. Se o renderizador PNG precisou reduzir texto via `min_size`, coloque o tamanho final em `size` antes de exportar. Leve o PNG final de referência para conferir fontes, quebras e recortes após a importação.

Apresente uma alteração gerada a partir de fotos ou a partir de um render como estudo conceitual. Revise se a IA deslocou esquadrias, paredes, mobiliário fixo, pontos de luz ou materiais que precisavam permanecer. Quando a precisão do projeto importar, aceite a geometria e as medidas do arquivo técnico verificado.
