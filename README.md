# Dynamic Programming: Coin Change & Edit Distance

**Número da Lista**: 4<br>
**Conteúdo da Disciplina**: Programação Dinâmica<br>

## Alunos

| Matrícula | Aluno |
| -- | -- |
| 180113097 | Daniel Coimbra dos Santos |
| 180066161 | Luis Henrique Luz Costa |

[Apresentação em vídeo](LINK_DO_VIDEO)

## Sobre

Este projeto é uma aplicação de terminal, escrita em Python puro, que **mostra a Programação Dinâmica acontecendo**. Em vez de apenas imprimir a resposta final, o programa desenha as tabelas de DP à medida que são preenchidas, explica cada decisão tomada e, no final, reconstrói a solução ótima a partir da tabela.

Escolhemos dois problemas clássicos do LeetCode que exercitam formas diferentes de pensar em DP:

| Problema | Dificuldade | Estrutura da tabela | O que a visualização destaca |
| -- | -- | -- | -- |
| [322 - Coin Change](https://leetcode.com/problems/coin-change/) | Medium | Vetor de 1 dimensão | Cada valor reaproveitando valores menores; por que o guloso falha |
| [72 - Edit Distance](https://leetcode.com/problems/edit-distance/) | Hard | Matriz de 2 dimensões | Dependência entre células vizinhas; reconstrução das operações |

O objetivo é que alguém que nunca viu o algoritmo consiga, só olhando a saída do terminal, entender **o que** está sendo calculado, **em que ordem** e **por quê**.

### Por que Programação Dinâmica?

Muitos problemas de otimização admitem uma solução recursiva natural: "a melhor resposta para o problema grande depende da melhor resposta de problemas menores". O problema é que, escrita de forma ingênua, essa recursão resolve **o mesmo subproblema muitas e muitas vezes**.

A Programação Dinâmica se aplica quando o problema tem duas propriedades:

1. **Subestrutura ótima**: a solução ótima do problema é formada por soluções ótimas de subproblemas. Se o jeito ótimo de formar 11 centavos termina com uma moeda de 5, então o que vem antes dela é obrigatoriamente o jeito ótimo de formar 6.
2. **Subproblemas sobrepostos**: os mesmos subproblemas aparecem repetidamente. Para formar 11 com moedas {1, 2, 5}, a recursão ingênua pergunta "qual o mínimo para 6?" por vários caminhos diferentes.

Quando as duas propriedades aparecem juntas, basta **calcular cada subproblema uma única vez e guardar o resultado em uma tabela**. É essa troca de memória por tempo que transforma algoritmos exponenciais em polinomiais.

Para tornar isso concreto, o programa calcula **exatamente** quantas chamadas a recursão sem memoização faria e compara com o número de subproblemas que a DP resolve:

| Entrada | Recursão ingênua | Programação Dinâmica |
| -- | --: | --: |
| Coin Change, moedas [1, 2, 5], valor 11 | 527 chamadas | 12 subproblemas |
| Coin Change, moedas [186, 419, 83, 408], valor 6249 | 850.578.520.558.356.208 chamadas | 6.250 subproblemas |
| Edit Distance, "horse" → "ros" | 77 chamadas | 24 células |

O segundo caso é um dos testes oficiais do LeetCode: a recursão ingênua levaria milhares de anos, enquanto a DP responde instantaneamente.

---

## Problema 1: Coin Change (LeetCode 322, Medium)

### Enunciado

Temos moedas de alguns valores (com quantidade ilimitada de cada uma) e um valor alvo. Queremos o **menor número de moedas** cuja soma é exatamente o valor alvo, ou `-1` se for impossível.

### Intuição

A primeira ideia costuma ser gulosa: "pegue sempre a maior moeda que couber". Com moedas de real isso funciona, mas não em geral. Com moedas **{1, 3, 4}** e valor **6**:

- **Guloso**: 4 + 1 + 1 = **3 moedas**
- **Ótimo**: 3 + 3 = **2 moedas**

Com moedas **{3, 5}** e valor **6**, o guloso pega 5, sobra 1 e simplesmente não encontra solução, embora 3 + 3 exista.

O raciocínio correto é olhar para a **última moeda** usada. Se ela foi `c`, o que vem antes dela é a melhor forma de montar `v - c`. Como não sabemos qual foi a última moeda, testamos todas e ficamos com a melhor.

### Recorrência

```
dp[v] = menor número de moedas que somam exatamente v

dp[0] = 0
dp[v] = min( dp[v - c] + 1 )   para cada moeda c <= v
```

Preenchemos o vetor de `0` até `amount`. Quando chegamos em `dp[v]`, todos os valores menores já estão calculados. Além do número de moedas, guardamos **qual moeda** deu o melhor resultado em cada posição; com isso é possível reconstruir a solução seguindo essas escolhas de trás para frente.

### Exemplo resolvido: moedas [1, 2, 5], valor 11

| v | moeda 1 | moeda 2 | moeda 5 | dp[v] |
| --: | :-: | :-: | :-: | :-: |
| 0 | | | | **0** |
| 1 | dp[0]+1 = 1 | não cabe | não cabe | **1** |
| 2 | dp[1]+1 = 2 | dp[0]+1 = 1 | não cabe | **1** |
| 3 | dp[2]+1 = 2 | dp[1]+1 = 2 | não cabe | **2** |
| 4 | dp[3]+1 = 3 | dp[2]+1 = 2 | não cabe | **2** |
| 5 | dp[4]+1 = 3 | dp[3]+1 = 3 | dp[0]+1 = 1 | **1** |
| 6 | dp[5]+1 = 2 | dp[4]+1 = 3 | dp[1]+1 = 2 | **2** |
| ... | | | | |
| 11 | dp[10]+1 = 3 | dp[9]+1 = 4 | dp[6]+1 = 3 | **3** |

Reconstrução: em 11 a melhor última moeda é 5 (resta 6); em 6 é 5 (resta 1); em 1 é 1 (resta 0). Resposta: **11 = 5 + 5 + 1**, ou seja, 3 moedas.

### Complexidade

- **Tempo**: O(amount × n), onde n é o número de tipos de moeda. Cada uma das `amount + 1` posições testa no máximo n moedas.
- **Espaço**: O(amount) para o vetor `dp` e o vetor de escolhas.

---

## Problema 2: Edit Distance (LeetCode 72, Hard)

### Enunciado

Dadas duas palavras `word1` e `word2`, encontrar o **menor número de operações** para transformar `word1` em `word2`. As operações permitidas são **inserir**, **remover** ou **substituir** um caractere.

Esse problema também é conhecido como **distância de Levenshtein** e aparece em corretores ortográficos, comparação de arquivos (`diff`) e alinhamento de sequências de DNA.

### Intuição

Olhe para o **último caractere** de cada palavra:

- Se forem **iguais**, eles não custam nada: o problema se reduz às duas palavras sem esse último caractere.
- Se forem **diferentes**, alguma operação precisa acontecer no final, e há exatamente três possibilidades:
  - **substituir** o último de `word1` pelo último de `word2` (os dois somem);
  - **remover** o último de `word1` (só ele some);
  - **inserir** o último de `word2` no fim de `word1` (o de `word2` fica resolvido).

Cada possibilidade gera um problema menor sobre **prefixos** das palavras. Como prefixos se repetem o tempo todo na recursão, usamos uma matriz onde a linha `i` representa os `i` primeiros caracteres de `word1` e a coluna `j` os `j` primeiros de `word2`.

### Recorrência

```
dp[i][0] = i                  (apagar i caracteres)
dp[0][j] = j                  (inserir j caracteres)

se word1[i-1] == word2[j-1]:
    dp[i][j] = dp[i-1][j-1]                         manter
senão:
    dp[i][j] = 1 + min( dp[i-1][j-1],               substituir (diagonal)
                        dp[i-1][j],                 remover    (cima)
                        dp[i][j-1] )                inserir    (esquerda)
```

Cada célula depende apenas da diagonal, de cima e da esquerda, então preencher **linha por linha** garante que tudo o que precisamos já está pronto.

### Exemplo resolvido: "horse" → "ros"

Matriz final (as células entre parênteses formam o caminho da solução reconstruída):

```
    | ∅   r   o   s
  --+----------------
  ∅ |(0)  1   2   3
  h | 1  (1)  2   3
  o | 2   2  (1)  2
  r | 3   2  (2)  2
  s | 4   3   3  (2)
  e | 5   4   4  (3)
```

Para descobrir as operações, partimos de `dp[5][3] = 3` e voltamos até `dp[0][0]`, perguntando em cada célula "de qual vizinho este valor veio?". O resultado é o alinhamento:

```
  word1:    h o r s e
  word2:    r o - s -
  operação: S = R = R
```

Ou seja: `horse` → `rorse` (substituir h por r) → `rose` (remover r) → `ros` (remover e). **3 operações**, exatamente a resposta do LeetCode.

### Complexidade

- **Tempo**: O(n × m), uma operação constante por célula.
- **Espaço**: O(n × m). Seria possível reduzir para O(min(n, m)) guardando só duas linhas, mas mantemos a matriz inteira porque ela é necessária para **reconstruir** as operações, que é a parte mais didática da demonstração.

---

## Screenshots

> Substitua pelos caminhos das imagens salvas no repositório.

![Menu principal](path/to/menu.png)
*Menu principal do projeto.*

![Coin Change](path/to/coin_change.png)
*Vetor DP do Coin Change sendo preenchido, com a célula atual destacada.*

![Edit Distance](path/to/edit_distance.png)
*Matriz do Edit Distance com o caminho ótimo e a transformação passo a passo.*

## Instalação

**Linguagem**: Python 3.8 ou superior<br>
**Framework**: Não se aplica (apenas biblioteca padrão, sem dependências externas)<br>

### Pré-requisitos

- Python 3.8+ instalado (`python --version` ou `python3 --version`)

### Passos

1. Clone o repositório:

   ```bash
   git clone <URL_DO_REPOSITORIO>
   cd dynamic-programming-project
   ```

2. Não há nada para instalar. Execute diretamente:

   ```bash
   python main.py
   ```

## Uso

Ao executar `python main.py`, aparece o menu principal:

```
================================================================
                  DYNAMIC PROGRAMMING PROJECT
        Projeto de Algoritmos - Universidade de Brasília
================================================================

  1 - Coin Change (LeetCode 322 - Medium)

  2 - Edit Distance (LeetCode 72 - Hard)

  0 - Sair
```

Cada problema abre um submenu com os exemplos oficiais do LeetCode, casos especiais escolhidos para a apresentação e a opção **P** para digitar uma entrada própria.

| Problema | Exemplos prontos |
| -- | -- |
| Coin Change | `[1,2,5]` e 11 · `[2]` e 3 (impossível) · `[1]` e 0 · `[1,3,4]` e 6 (contraexemplo do guloso) · `[186,419,83,408]` e 6249 (caso grande) |
| Edit Distance | `horse` → `ros` · `intention` → `execution` · `""` → `abc` · `sunday` → `saturday` |

Toda demonstração segue as mesmas cinco etapas:

1. **Modelagem**: o que `dp` significa e qual é a recorrência.
2. **Casos base**: a tabela antes de qualquer cálculo.
3. **Preenchimento**: cada célula com os candidatos avaliados e a escolha feita. A célula atual aparece entre colchetes `[ ]`.
4. **Reconstrução**: o caminho de volta pela tabela, destacado entre parênteses `( )`, e a solução concreta (quais moedas, quais operações).
5. **Por que DP?**: comparação com a recursão ingênua e, no Coin Change, com a estratégia gulosa.

### Opções de linha de comando

| Comando | Efeito |
| -- | -- |
| `python main.py` | Menu interativo |
| `python main.py --step` | Pausa entre as etapas (ENTER para avançar). Ideal para gravar a apresentação |
| `python main.py --demo` | Executa todos os exemplos em sequência, sem interação |
| `python main.py --no-color` | Desativa as cores ANSI (os marcadores `[ ]` e `( )` continuam) |

### Exemplo de execução (trecho)

```
  Valor 11:
    moeda   1 -> dp[10] + 1 = 2 + 1 = 3
    moeda   2 -> dp[9] + 1 = 3 + 1 = 4
    moeda   5 -> dp[6] + 1 = 2 + 1 = 3  <- melhor
    => dp[11] = 3  (última moeda: 5)
  valor |  0    1    2    3    4    5    6    7    8    9   10   11
  ------+------------------------------------------------------------
  dp    |  0    1    1    2    2    1    2    2    3    3    2   [3]

--- 4. Reconstrução da solução ---------------------------------

  Em   11, a melhor última moeda foi   5  ->  restam 6
  Em    6, a melhor última moeda foi   5  ->  restam 1
  Em    1, a melhor última moeda foi   1  ->  restam 0

  Resposta: 3 moeda(s)   11 = 5 + 5 + 1
```

```
  Linha 2: prefixo 'ho'
    dp[2][1]  'o' x 'r': diferentes -> 1 + min(S=1, R=1, I=2) = 2
    dp[2][2]  'o' x 'o': iguais -> copia a diagonal dp[1][1] = 1
    dp[2][3]  'o' x 's': diferentes -> 1 + min(S=2, R=3, I=1) = 2

  Transformação passo a passo:
    0. 'horse'
    1. 'rorse'          (substituir 'h' por 'r')
    2. 'rose'           (remover 'r')
    3. 'ros'            (remover 'e')

  Resposta: 3 operação(ões)
```

## Testes

Os testes usam apenas o módulo `unittest` da biblioteca padrão. Na raiz do projeto:

```bash
python -m unittest discover tests -v
```

São 44 testes, organizados em:

- **Exemplos oficiais do LeetCode** para os dois problemas, incluindo o caso grande `[186, 419, 83, 408]` com valor 6249.
- **Casos de borda**: valor zero, lista de moedas vazia, moedas maiores que o valor, moedas repetidas e fora de ordem, palavras vazias, palavras idênticas, palavra invertida.
- **Comparação com força bruta**: centenas de entradas aleatórias (com semente fixa, portanto reprodutíveis) comparadas com uma implementação de referência independente.
- **Reconstrução**: as moedas reconstruídas somam o valor alvo e têm a quantidade ótima; as operações reconstruídas, quando aplicadas a `word1`, produzem exatamente `word2` com o custo mínimo.
- **Contagem de chamadas**: a fórmula usada para contar as chamadas da recursão ingênua é conferida contra uma recursão real instrumentada.
- **Demonstração**: a saída didática contém a resposta correta e continua curta para entradas grandes.

## Estrutura do Projeto

```
dynamic-programming-project/
├── README.md                        este documento
├── main.py                          menu interativo e opções de linha de comando
├── src/
│   ├── __init__.py                  exporta coin_change e min_distance
│   ├── coin_change.py               LeetCode 322: algoritmo, reconstrução e demonstração
│   ├── edit_distance.py             LeetCode 72: algoritmo, reconstrução e demonstração
│   └── printer.py                   cores, títulos e desenho das tabelas DP
├── tests/
│   ├── test_coin_change.py          testes do Coin Change
│   └── test_edit_distance.py        testes do Edit Distance
└── presentation/
    └── presentation_script.md       roteiro da apresentação em vídeo (5 minutos)
```

Cada módulo de algoritmo separa duas responsabilidades: as funções puras (`coin_change`, `min_distance`, `reconstruct...`), que são as testadas, e a função `demonstrate`, que apenas narra a execução usando o `printer`. Assim a lógica do algoritmo não fica misturada com a formatação da saída.

## Conclusões

Os dois problemas mostram a mesma receita de Programação Dinâmica aplicada a estruturas diferentes:

1. **Definir o subproblema** com precisão (`dp[v]`, `dp[i][j]`). Essa é a parte mais difícil e a mais importante.
2. **Escrever a recorrência** olhando para a última decisão (a última moeda, o último caractere).
3. **Definir os casos base** e uma **ordem de preenchimento** em que as dependências já estejam prontas.
4. **Reconstruir** a solução guardando, ou deduzindo, qual escolha gerou cada valor.

O Coin Change deixa claro que uma estratégia gulosa intuitiva pode falhar e que a DP, por examinar todos os subproblemas, garante o ótimo e consegue até **provar** que não existe solução. O Edit Distance mostra que a mesma ideia escala para duas dimensões e que a tabela não serve só para a resposta numérica: ela também guarda o caminho até ela.

Por fim, a comparação com a recursão ingênua deixa o ganho mensurável. Para o caso grande do Coin Change, passamos de cerca de 8,5 × 10¹⁷ chamadas para 6.250 subproblemas, uma diferença entre o impossível e o instantâneo.

## Referências

- LeetCode 322 - Coin Change: https://leetcode.com/problems/coin-change/
- LeetCode 72 - Edit Distance: https://leetcode.com/problems/edit-distance/
- CORMEN, T. H. et al. *Algoritmos: Teoria e Prática*. 3. ed. Capítulo 15: Programação Dinâmica.
- KLEINBERG, J.; TARDOS, É. *Algorithm Design*. Capítulo 6: Dynamic Programming.
