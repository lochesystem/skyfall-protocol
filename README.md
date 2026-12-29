# Skyfall Protocol • Base Zero

Embarque na última nave da estação, escolha um destino por setor e abra caminho até Terra Nova. Jogo de tiro vertical em Canvas com campanha e Arcade independente.

## Para jogar

Baixe o arquivo completo `index.html` desta branch e abra em um navegador moderno. O HTML traz os sprites, a fonte e o áudio. No celular, use um navegador que execute JavaScript em arquivos locais. A prévia de um gerenciador de arquivos pode mostrar somente texto ou uma tela vazia.

Ao abrir o arquivo local em tela horizontal, o jogo inicia em paisagem. Se estiver hospedado, acrescente `?landscape=1` para entrar em paisagem ou `?landscape=0` para entrar em retrato. Para trocar, abra **Opções** fora do voo. A ativação de tela cheia e o bloqueio da orientação dependem do navegador.

| Ação | Gamepad padrão | Teclado e mouse | Toque |
|---|---|---|---|
| Escolher | Direcional ou analógico, A | Setas ou WASD, Enter | Toque no destino e em Decolar |
| Voltar | B | Esc | Seta no alto |
| Abrir mapa e hangar | LB e RB | Q e E | Botões da base |
| Voar e atirar | Analógico, A ou RT | WASD ou setas, espaço ou clique | Arrastar |
| Laser de fótons | Y (botão superior) | Q ou E | Cristal acima da esquiva |
| Esquivar | LB ou RB | Shift ou K | Botão ou segundo dedo |
| Pausar | Start | P ou Esc | Pausa |

O **Manual de voo** em Opções demonstra os controles, a esquiva, o Nácar e o laser de fótons. Alguns navegadores exigem um toque ou uma tecla antes de liberar áudio ou tela cheia quando se usa um controle.

## Laser de fótons

A Vanguarda e a nave do Arcade podem coletar até três cristais. Cada segmento dourado ao redor do botão representa um disparo. O laser acompanha a nave por 1,2 s. Mova-se para varrer uma formação ou mantenha o feixe sobre um alvo resistente para concentrar o dano. Na campanha, as cargas restantes passam para o setor seguinte e ficam reservadas se você trocar de nave.

## Jornada

- A Base Zero acompanha o avanço entre as órbitas. Cada setor oferece três destinos. A rota escolhida tem um chefe, independentemente do risco. São nove planetas e 27 combinações de três vitórias, seguidas de um salto para Terra Nova.
- Gliese-C, Zephyr-7 e Titan-B oferecem caminhos seguros. Avalon-4, Kronos-II e Cydonia têm meteoros. Xenos-IX, Obsidian e Nebula-9 têm emboscadas. Contornar o evento opcional custa apenas o bônus.
- Cada vitória rende 100, 125 ou 150 sucatas e um circuito. Destruir três meteoros verdes vale mais 35 sucatas. Abater o líder rende um circuito extra. O bônus só é depositado na vitória do setor.
- A estação repara o casco e repõe as duas vidas no início de cada setor. A configuração de duas armas especiais e três passivas acompanha a nave. O kit de emergência é consumido se um dano não letal deixar o casco abaixo de 30%.
- A Titã exige o projeto do primeiro setor, 90 sucatas e um circuito. A Sentinela exige o segundo projeto, 130 sucatas e dois circuitos. Depois de fabricar, escolha **Equipar**. Melhorias da oficina pertencem à nave equipada.

## Salvamento

O perfil é local ao navegador e à origem do jogo. A campanha e o Arcade têm pontuações separadas. Reabrir durante o combate permite reiniciar o setor. Uma derrota ou retirada mantém os setores concluídos. Uma nova jornada mantém saldo, naves, melhorias permanentes e projetos. Apagar os dados do navegador pode apagar o perfil. O arquivo local e a versão hospedada não compartilham automaticamente o mesmo perfil.

## Desenvolvimento

A branch parte de `b633141`. A simulação avança a 60 passos por segundo. O desenho do mapa usa texturas calculadas em blocos durante a navegação. O Arcade conserva as ondas e os mapas originais. O HTML é a única dependência para jogar.

As verificações de desenvolvimento estão em `tests`. Para repeti-las com Python e Playwright instalados, use `python tests/check.py` para os casos rápidos ou `python tests/check.py --routes` para incluir as campanhas automatizadas nas duas orientações. Defina `CHROMIUM` se quiser indicar um executável já instalado. O piloto existe apenas nos testes.
