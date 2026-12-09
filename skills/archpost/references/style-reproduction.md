# Estilo de Instagram e preset de marca

Use esta referência quando o usuário pedir para repetir o estilo de um perfil, de um post já aprovado ou de uma série. Consulte [perfil de marca](brand-profile.md) para observar a conta. Trate cada item como uma de duas coisas: evidência do perfil, ou decisão editorial validada nos posts feitos com o usuário. Um registro parcial informa somente o que foi observado.

## Construir o preset

- Observe capas e, quando abertas, as páginas internas. Anote proporção, crop na grade, cores, pesos de título, densidade, origem das fotos, posição do rodapé e tom da legenda. Para tornar o encerramento idêntico ao Instagram, use um arquivo original ou uma captura autorizada do encerramento. Quando faltar esse material, reaproveite o encerramento da série do usuário.
- Mantenha `brand-profile.json` para evidências e um `brand-preset.json` para decisões aplicáveis. Use configurações por conta e guarde fora da pasta distribuída da skill. Nome, marca, fotografia de cliente e link para design privado entram na configuração do projeto.
- Para reutilizar um preset existente, procure-o junto ao perfil de marca, nos arquivos do projeto ou no armazenamento persistente do usuário. Confirme `account` quando estiver presente antes de aplicar. Um arquivo de outra marca ou um preset genérico exige uma escolha de direção antes de receber a assinatura da conta.
- Separe `cover`, `body` e `closing`. Registre o canvas, a hierarquia de fontes, a paleta, a assinatura e as regras de uso de fotos. Em cada post, escolha um enquadramento compatível com o novo assunto. Use as mesmas margens e assinatura, ajuste as quebras do texto à leitura e preserve as imagens originais fora do slide.
- Guarde a revisão de texto e render que o usuário viu. Para Canva, salve junto a composição editável e os PNGs de referência. Se a integração der acesso a um modelo aprovado, reutilize-o conforme as operações disponíveis, com acesso restrito.

## Reusar o encerramento

A última cena do JSON é a posição reservada ao encerramento. Aplique o preset para manter a mesma pergunta, composição, assinatura e posições, substituindo a foto, o texto curto e a descrição acessível.

```text
python scripts/apply_closing.py editavel/composicao-rascunho.json --preset brand-preset.json --output editavel/composicao.json --image assets/originais/01-sala.png --body "A gente começaria pelo detalhe que mais tem a ver com você." --alt "Vista da sala com a proposta aplicada."
```

Mantenha os JSONs de entrada e saída na mesma pasta de composição, para preservar os caminhos relativos. Depois renderize e confira se o texto cabe, se a foto ocupa o quadro e se a arte foi exportada na proporção prevista. Exporte PPTX caso o usuário queira editar no Canva. O preset editorial incluído em `assets/editorial-architecture.json` pode ser usado como ponto de partida sem marcas de clientes.
