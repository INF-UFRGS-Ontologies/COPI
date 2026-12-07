# Candidata a release da COPI com o corpus do núcleo v2 (2026-12-03)

Branch `feat/copi-v2-release-candidate`, a partir de `feat/copi-floc-v1`. Sem merge em `main`, sem
tag, sem release publicada, sem push. `copi-core.ttl` não foi tocado.

## O que entrou

- `components/v2/`: os dois commits do branch `copi-core-v2` que faltavam aqui (a propriedade
  'definition defect', COPI_0001097, e os correspondentes de Hirtz como rótulos alternativos). O
  export depende deles.
- `components/copi-enriched.owl`: export do COPIeditor em `c73b00d` (rodada ODR-027, tabela de
  identidade de função, regra de honestidade, correção de herança). `copi-iri-map.tsv`: o registro
  do editor (1340 linhas).
- `components/copi-obsolete.ttl`: 162 classes da release v2026-10-03 que o export não tem mais,
  como `owl:deprecated` (`scripts/gen_obsolete_component.py`).
- `components/copi-vocab.ttl`: só texto (definição de level; nota em flow rate).
- `copi-edit.owl`, `copi-odk.yaml`, `Makefile`, `copi.Makefile`, `catalog-v001.xml`: núcleo v2,
  obsoletos, ciclo de vida e especificações de função como componentes; as duas pontes como
  módulos avulsos.
- Suíte do copi-floc: o controle `t10-orphan` agora gera o seu arquivo; `floc_function_specs.tsv`
  sem COPI_0000195 e com COPI_0000537; códigos de exemplo no estilo do tep3.

## Verificado

| Verificação | Resultado |
|---|---|
| IRIs da release v2026-10-03 presentes | 767 de 767 |
| HermiT sobre tudo junto (núcleos, vocab, export, obsoletos, copi-floc, ciclo de vida, funções, as duas pontes, alinhamento, IOF Maintenance) | consistente, nenhuma classe insatisfazível, nenhuma equivalência inferida não declarada; 13 s |
| Perfil OWL 2 DL do mesmo conjunto | dentro do perfil |
| Suíte do copi-floc | 77 de 77 (`floc-tests.log`) |
| `make floc-functions-check` | em dia (21 classes) |
| Check do núcleo v2 (`check.py`) | 53 de 53 |
| Guards | 11 de 12; falha o guard 10 |
| `copi-edit.owl` carrega com todos os imports pelo catálogo | sim |

Diff contra a release v2026-10-03 (`diff-vs-v2026-10-03.csv`, uma linha por IRI):

| | IRIs |
|---|---|
| na release | 767 |
| na candidata | 1320 |
| novos | 553 |
| obsoletos (`owl:deprecated`) | 166: 7 com `dcterms:isReplacedBy`, 68 com `oboInOwl:consider`, 91 sem ponteiro |
| vivos nas duas | 601 |
| com rótulo em inglês mudado | 4 |
| que perderam o rótulo em português | 266 |
| com rótulo em português mudado | 5 |
| com pai nomeado mudado | 367 |
| com `owl:equivalentClass`: release → candidata | 161 → 43 (147 classes da release passam a `subClassOf`; 12 fazem o caminho inverso) |

## Não verificado

- O `Makefile` é gerado pelo ODK; a linha `OTHER_SRC` foi editada à mão para refletir o
  `copi-odk.yaml`. `update_repo`, `make test` e os alvos de release do ODK não foram rodados.
- As consultas do tep3 não foram rodadas contra esta candidata; o tep3 não foi alterado.
- `docs/copi-floc.html` e a documentação gerada não foram regeneradas.

## Export refeito depois da correção de herança das windings (2026-12-03)

`components/copi-enriched.owl` é agora o export do COPIeditor em `c73b00d`. Contra o anterior
(`aa68a00`): as mesmas 968 classes declaradas; stator winding, transformer winding, transformer
primary winding e power transformer primary winding passam a ter `hasFunction` 'transmitting
function' e as anotações 'primary function' e 'identity function' (herdadas de conductor pela
cadeia de gênero); 'transmitting process' recebe quatro definições a mais, uma de cada linha.
O registro de IRIs e `copi-obsolete.ttl` não mudaram.

Refeito com este export: IRIs da release presentes (767 de 767; 166 obsoletos, 7/68/91); HermiT
sobre tudo junto (consistente, nenhuma insatisfazível, 12 s) e perfil OWL 2 DL; suíte do
copi-floc (77 de 77, `floc-tests.log`); `floc-functions-check` (em dia); guards (11 de 12, o
mesmo guard 10). O diff contra a release (`scripts/release_diff.py`, que agora gera a tabela)
saiu idêntico byte a byte. O check do núcleo v2 não foi rodado de novo: não lê o export, e os
arquivos que lê não mudaram.

Para ler antes de autorizar, além do que já estava listado: o export escreve uma definição por
linha do corpus que nomeia a classe de função ou de processo, e 121 classes saem com mais de uma
definição em inglês ('regulating process' tem 30, 'containing process' 18, 'transmitting process'
15). Nas 11 espécies com herança refeita, a definição de processo que a sessão escreveu para o
processo antigo sai como definição do processo herdado, e o axioma semiformal, o axioma em lógica
de primeira ordem e a justificativa de classe primitiva de elbow, process column e overpressure
protector ainda citam a função antiga (`author-review.csv` do COPIeditor, marca "texto anterior à
correção de herança").

## Ajustes de 2026-12-04

A candidata fica fixada por commit (a ponta deste branch), sem tag, sem merge e sem push, até a
decisão da release pública. As seções acima descrevem os estados anteriores; esta vale para a ponta.

- **Guard 10** reescrito (`guard-10-stp-not-planned.sparql`): afirma a decisão do ODR-024, signal
  transmission process é `bfo:process` e não é planned process.
- **Guard 13**, novo: nenhuma entidade da COPI com dois `rdfs:label` ou duas `skos:definition`
  na mesma língua.
- **Export** do COPIeditor em `e4beed7`: um rótulo e uma definição por classe e por língua;
  COPI_0000371 com o rótulo 'valve seat' e 'seat' como alternativo; rótulo em português da
  release restaurado em 266 classes (419 das 964 classes vivas do export seguem sem); os textos
  anteriores à correção de herança não saem em 11 classes.
- **`copi-obsolete.ttl`**: comentário público, neutro e uniforme em cada classe; o processo
  obsoleto segue o apontamento da função.
- **Pontes**: seguem como módulos avulsos.
- **Notas da release**, rascunho em inglês: `RELEASE-NOTES-draft.md`.

| Verificação | Resultado |
|---|---|
| IRIs da release v2026-10-03 presentes | 767 de 767 |
| Obsoletos | 166: 11 `isReplacedBy`, 90 `consider`, 65 sem ponteiro (eram 7, 68 e 91) |
| HermiT sobre tudo junto | consistente, nenhuma insatisfazível, 12 s |
| Perfil OWL 2 DL | dentro do perfil |
| Suíte do copi-floc | 77 de 77 |
| `floc-functions-check` | em dia |
| Guards | 12 de 13; o guard 10 passa; falha o guard 13 |
| Diff contra a release | 553 novos, 166 obsoletos, 601 vivos nas duas; rótulo em inglês mudado em 3; nenhum rótulo em português perdido, 4 mudados; pai mudado em 367; equivalência 161 → 43 |

O guard 13 falha em uma classe, fora do export: COPI_0000089 'heat exchange' tem 'troca de calor'
em `copi-core.ttl` (congelado) e 'troca térmica' em `copi-core-v2.ttl`. Não foi alterado.
O check do núcleo v2 não foi rodado de novo: não lê o export, e os arquivos que lê não mudaram.

## Últimos ajustes de 2026-12-04

- **COPI_0000089**: em `copi-core-v2.ttl` o rótulo em português volta a "troca de calor", como no
  núcleo congelado (fonte em `ann_ops.py` e `gen.py`; arquivo regenerado, 4 linhas mudam). Era o
  único rótulo em que o v2 diferia do núcleo congelado, entre as 25 entidades que os dois rotulam.
- **Export** do COPIeditor em `d28f347`: os 28 processos de função da Functional Basis saem com
  definição gerada por regra, em inglês e português, com `skos:editorialNote` dizendo que é
  gerada; os 4 stubs obsoletos do export têm o mesmo comentário dos outros. Seguem sem definição
  em inglês 53 das 964 classes vivas do export: 51 classes de parte sem linha própria e 2 funções.

| Verificação | Resultado |
|---|---|
| IRIs da release v2026-10-03 presentes | 767 de 767 |
| Obsoletos | 166: 11 `isReplacedBy`, 90 `consider`, 65 sem ponteiro |
| HermiT sobre tudo junto | consistente, nenhuma insatisfazível, 12 s |
| Perfil OWL 2 DL | dentro do perfil |
| Suíte do copi-floc | 77 de 77 |
| `floc-functions-check` | em dia |
| Guards | 13 de 13 |
| Check do núcleo v2 (`check.py`) | 53 de 53 |
| Diff contra a release | 553 novos, 166 obsoletos, 601 vivos nas duas; rótulo em inglês mudado em 3; nenhum rótulo em português perdido, 3 mudados; pai mudado em 367; equivalência 161 → 43 |

## Ancestrais perdidos: tabela de decisões e guarda 1 (2026-12-07)

`ancestor-decisions.tsv` tem uma linha por grupo de ancestrais que classes vivas da release v2026-10-11 perdem na
candidata. Os grupos A1–A11 são os de `DECISIONS.md` da auditoria de 7/12 (COPIeditor
`recovery/candidate-audit-2026-12-07/`). Colunas pedidas: ancestral, número de classes, decisão, razão, data,
referência. Há duas colunas a mais: `grupo` e `classes`. Em `classes`, vazio quer dizer toda classe viva que perde
um desses ancestrais; "obsoletas" quer dizer as classes obsoletas na candidata; uma lista restringe a linha a
essas classes. A coluna separa, por exemplo, Assembly restaurada (130) de Assembly pendente (2).

`scripts/guard_ancestor_decisions.py` (guarda 1): nenhum IRI vivo da v2026-10-11 perde, na candidata, ancestral
BFO, IOF Core ou do núcleo da COPI sem linha na tabela. Ele lê os dois builds HermiT de `copi-edit.owl` (a
receita está no cabeçalho do script) e usa a mesma leitura de ancestrais da auditoria. Testes:
`scripts/tests/test_guard_ancestor_decisions.py` (7, com casos negativos). Em 7/12 a candidata tinha 1253 perdas
desses grupos, todas com linha. Sem a tabela a guarda falha nas 1253; sem a linha A2, falha nas 36 de
COPI_0000024. Na candidata `9eaf755`, sem tabela, eram 1383. O script não roda no `make guards`, porque precisa
do build da release.
