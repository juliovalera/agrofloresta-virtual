# AGROFLORESTA VIRTUAL – Faça o Seu Jogo

> **Projeto educacional com finalidade pedagógica e demonstrativa.**
> Versão 1.0.0 | CIEBP 2026

---

## Sobre o Projeto

**AGROFLORESTA VIRTUAL – Faça o Seu Jogo** é uma adaptação digital, em forma de jogo interativo, inspirada em um jogo de tabuleiro pedagógico sobre agrofloresta, sustentabilidade e pensamento computacional.

O projeto transforma a experiência de um jogo físico em uma **versão digital interativa, visual e didática**, adequada para:

- Apresentação presencial em mentoria/formação de professores
- Uso com estudantes dos **anos finais do Ensino Fundamental**
- Uso com estudantes do **Ensino Médio**

---

## Observação Importante

> Este software é uma **adaptação digital autoral de caráter educacional**, inspirada em materiais pedagógicos preexistentes do CIEBP, **sem pretensão de substituir oficialmente o material original**.
>
> Uso permitido exclusivamente para fins educacionais não comerciais.

---

## Créditos

**Desenvolvimento e adaptação digital:**
Júlio César Valera

**Créditos de adaptação e referências pedagógicas:**
- Secretaria da Educação do Estado de São Paulo
- CIEBP – Centro de Inovação da Educação Básica Paulista
- Jonatas Varela dos Santos Fernandes
- Lygia Donato de Mello
- Rodrigo Ferreira

---

## Contexto Pedagógico

O jogo demonstra como conceitos de:

- Agrofloresta e sistemas agroflorestais
- Sustentabilidade e preservação da biodiversidade
- Produção agrícola sustentável
- **Pensamento Computacional** (decomposição, algoritmos, reconhecimento de padrões)
- Lógica de programação

...podem ser trabalhados em um **jogo educativo digital**.

---

## Requisitos

- Python 3.8 ou superior
- Pygame 2.1.0 ou superior

---

## Instalação

```bash
# 1. Clone ou copie a pasta agrofloresta_virtual para seu computador

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute o jogo
python main.py
```

---

## Como Executar no VS Code

1. Abra a pasta `agrofloresta_virtual` no VS Code
2. Abra o terminal integrado (`Ctrl + `` `)
3. Execute:
   ```bash
   pip install pygame
   python main.py
   ```

---

## Controles

| Ação | Descrição |
|------|-----------|
| **Clic nos botões** | Toda interação é feita com o mouse |
| **Botão Som** | Liga ou desliga os efeitos sonoros |
| **F11** | Alternar modo tela cheia |
| **Roda do mouse** | Rolar telas de texto |
| **ESC / Backspace** | Voltar ao menu (em telas de info) |

---

## Mecânicas do Jogo

### Estrutura de um Turno
1. **Role o Dado D12** → obtém pontos de ação (mínimo 3, máximo 6)
2. **Use as ações disponíveis**, cada uma custando 1 ou 2 pontos:
   - **Avançar** (1 PA): move 1 casa no caminho
   - **Agir na Casa** (1 PA): executa ação do tipo de casa atual
   - **Plantar** (2 PA): planta na casa de Plantio (requer sementes ou mudas)
3. **Encerre o Turno** ou aguarde os pontos acabarem

### Tipos de Casa
| Casa | Ação | Efeito |
|------|------|--------|
| 🌳 Floresta | Observar | +1 Biodiversidade, +1 Sustentabilidade |
| 💧 Água | Coletar | +1 Água no inventário |
| 🌱 Solo Fértil | Examinar | +1 Matéria Orgânica |
| 🌿 Plantio | Plantar | Gasta sementes/mudas → +Árvores |
| 🌾 Cultivo | Colher | +1 Cultivo, +1 Moeda |
| 🦋 Animais | Proteger | +1 Biodiversidade, +1 Sustentabilidade |
| 🏪 Mercado | Negociar | Cultivos → Moedas |
| ⚡ Desafio | Questão de PC | Acerto → Bônus |
| 🌦 Evento | Automático | Carta positiva ou negativa |
| ⚠️ Degradação | Recuperar | Gasta recursos → +4 Sustentabilidade |
| ♻️ Compostagem | Compostar | Gasta mat. org. → +3 Sustentabilidade |
| ✨ Recuperação | Automático | +2 Sustentabilidade |
| 🏆 Chegada | Final | Verifica vitória |

### Recursos
- **Água, Sementes, Mudas, Matéria Orgânica, Moedas** — inventário (podem ser gastos)
- **Árvores, Cultivos, Biodiversidade** — estatísticas cumulativas
- **Sustentabilidade** — pontuação principal (meta: 40 pontos)

---

## Objetivos de Aprendizagem

Ao jogar, o estudante exercita:

1. **Pensamento Computacional**: cada turno é como programar um agente com comandos sequenciais (avançar, agir, plantar quando necessário)
2. **Decomposição**: dividir o problema (cumprir o objetivo) em partes menores (ações por turno)
3. **Reconhecimento de Padrões**: identificar quais casas beneficiam quais recursos
4. **Planejamento e Estratégia**: priorizar ações com pontos de ação limitados
5. **Conceitos de Agrofloresta**: compreender os sistemas de produção sustentável
6. **Sustentabilidade**: equilibrar produção e preservação

---

## Cartas de Objetivo (sorteadas por partida)

1. **Pioneiros da Floresta** – Plantar 3 árvores e 2 cultivos
2. **Ciclo da Água** – Coletar água, plantar árvores e visitar floresta
3. **Equilíbrio do Ecossistema** – Árvores, cultivos e solos férteis
4. **Renascimento da Terra** – Recuperar áreas degradadas
5. **Guardiões da Biodiversidade** – Alcançar biodiversidade mínima
6. **Cadeia Produtiva Verde** – Ciclo completo de produção sustentável

---

## Modos de Jogo

| Modo | Turnos | Descrição |
|------|--------|-----------|
| **Normal** | 20 | Partida completa |
| **Demo** | 12 | Partida rápida para demonstração (5-8 min) |

---

## Estrutura de Arquivos

```
agrofloresta_virtual/
├── main.py              # Ponto de entrada
├── requirements.txt     # Dependências
├── README.md            # Este arquivo
└── src/
    ├── __init__.py
    ├── config.py         # Constantes e configurações
    ├── data.py           # Cartas, eventos, desafios, mensagens
    ├── asset_generator.py # Geração de gráficos por código
    ├── board.py          # Lógica e desenho do tabuleiro
    ├── player.py         # Estado e ações do jogador
    ├── cards.py          # Sistema de cartas (objetivos, eventos)
    ├── ui.py             # Componentes de interface
    └── game.py           # Motor principal (máquina de estados)
```

---

## Decisões de Design Documentadas

> As seguintes decisões foram tomadas pelo desenvolvedor por não haver detalhamento integral do jogo físico original:

- **Caminho serpentinado 8×8** com 43 casas (adaptação pedagógica)
- **Dado D12** com fórmula de pontos de ação: `max(3, dado // 2)`
- **Sistema de inventário** com recursos gastáveis e estatísticas cumulativas
- **8 desafios de Pensamento Computacional** com questões de múltipla escolha
- **14 cartas de evento** (8 positivas, 6 negativas) — proporção deliberada para jogo não punitivo
- **Condição de vitória dupla**: cumprir objetivo E atingir 40 pontos de sustentabilidade
- **Modo Demo** com 12 turnos para demonstrações presenciais de ~8 minutos

---

## Possibilidades Futuras de Expansão

- Modo 2 jogadores local
- Trilha sonora e efeitos sonoros
- Mais cartas de evento e objetivo
- Sistema de conquistas e recordes
- Modo "Construção Livre" (sem caminho fixo)
- Versão web com Pygame Zero ou Pyodide
- Modo "Professor": edição de regras em tempo real

---

*AGROFLORESTA VIRTUAL – Faça o Seu Jogo | CIEBP 2026 | Desenvolvido por Júlio César Valera*
