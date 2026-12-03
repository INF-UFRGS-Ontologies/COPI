# Candidata a release da COPI com o corpus do núcleo v2 (2026-12-03)

Branch `feat/copi-v2-release-candidate`, a partir de `feat/copi-floc-v1`. Sem merge em `main`, sem
tag, sem release publicada, sem push. `copi-core.ttl` não foi tocado.

## O que entrou

- `components/v2/`: os dois commits do branch `copi-core-v2` que faltavam aqui (a propriedade
  'definition defect', COPI_0001097, e os correspondentes de Hirtz como rótulos alternativos). O
  export depende deles.
- `components/copi-enriched.owl`: export do COPIeditor em `aa68a00` (rodada ODR-027, tabela de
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
