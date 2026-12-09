# Captura de vistas no SketchUp e no LayOut

Use quando a postagem depender de uma revisão de um projeto existente. Confirme aplicativo e versão que conseguem abrir os arquivos. Prefira arquivos originais e referências disponíveis ao trabalhar com precisão. Preserve a revisão de entrada e grave apenas saídas em um destino autorizado.

## SketchUp (.skp)

1. Abra o modelo que o usuário indicou, confira unidades e selecione a cena aprovada. Preserve posição de câmera, posição das aberturas e elementos que o briefing manda manter.
2. Exporte a vista como PNG. Use **File → Export → 2D Graphic** no desktop ou, se o usuário quiser automatizar a captura e tiver acesso ao Console Ruby do SketchUp, execute o exemplo abaixo após trocar o caminho pelo destino autorizado.
3. Para uma perspectiva com render convencional, use o renderizador disponível no ambiente da equipe. Para explorar opções com IA, use a vista PNG ou a função AI Render em uma instalação compatível. Inspecione as mudanças de geometria, acabamentos e luz em relação ao modelo.

```ruby
destination = "C:/projeto/exports/sala-cena-01.png"
model = Sketchup.active_model
raise "Abra o modelo no SketchUp." unless model
raise "Escolha um nome novo." if File.exist?(destination)

view = model.active_view
height = (2160.0 * view.vpheight / view.vpwidth).round
ok = view.write_image(
  filename: destination, width: 2160, height: height, antialias: true
)
raise "Falha na exportação." unless ok && File.file?(destination)
```

A captura usa a vista ativa. Confira as proporções da imagem e escolha uma moldura 4:5 na composição quando esse for o formato do post. A captura local não altera a geometria do SKP. Para automatizar seleção de cenas de modelos ou exportação em lote, confirme versão, nomes das cenas e ambiente com o usuário.

## SketchUp LayOut (.layout)

1. Abra a prancha junto com o modelo referenciado. Em **Document Setup → References**, confira se a versão do SKP está ligada e use **Update** só quando a revisão for a que o usuário aprovou.
2. Exporte PDF para preservar a prancha como documento. Exporte PNG para a composição social. A imagem de uma planta no carrossel é um apoio visual. Identifique diagramas sem escala.
3. Se houver SketchUp Desktop com a API Ruby do LayOut disponível, o exemplo abaixo exporta uma cópia PDF da referência aberta. Faça a atualização de referências pelo LayOut antes de executar o exemplo.

```ruby
source = "C:/projeto/pranchas/interiores.layout"
destination = "C:/projeto/exports/interiores-revisao-01.pdf"
raise "Escolha um nome novo." if File.exist?(destination)

document = Layout::Document.open(source)
document.export(destination)
raise "Falha na exportação." unless File.file?(destination)
```

Use a pasta de exportação do usuário. Guarde, por ambiente, a câmera, a revisão do modelo e o nome do gráfico que alimenta o post. Se a instalação ou a API não estiver acessível, use uma vista PNG de SketchUp ou um PNG/PDF do LayOut entregues pela equipe.

## Referências de API

- [SketchUp View#write_image](https://ruby.sketchup.com/Sketchup/View.html#write_image-instance_method)
- [Layout::Document#export](https://ruby.sketchup.com/Layout/Document.html#export-instance_method)
- [Referências de modelos no LayOut](https://help.sketchup.com/en/layout/managing-model-references)
