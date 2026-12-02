# copi-floc 1.0.0-rc.1 — relatório (2026-11-27, fechado em 2026-12-01; três rodadas de revisão do autor aplicadas no mesmo dia)

Branch `feat/copi-floc-v1`, criado de `copi-core-v2`, só com commits locais. Sem merge, rebase, push, release ou tag. `copi-core.ttl`, `copi-enriched.owl`, `copi-vocab.ttl` e `components/v2/` não foram tocados (`git diff copi-core-v2` vazio nesses caminhos).

## 1. Decisões do autor em 2026-12-01

| Ponto | Decisão | Feito |
|---|---|---|
| Rótulos das classes de nível | "…-level specification" | gravados, com definições, exemplos e axiomas semiformais e em FOL |
| Bloco de IDs das classes geradas | ID da função + 10000 (COPI_0010000–COPI_0019999) | componente gerado e commitado; `make floc-functions` |
| deploy.yml, index.php, .htaccess, README | nada por enquanto | nada trazido |
| Testes offline | baixar o AnnotationVocabulary e mapear no catálogo | `mirror/iof-annotation-vocabulary.rdf` (IOF 202603, sem imports) e entrada no catálogo |

Sobre os arquivos não trazidos, para quando a publicação for decidida: `index.php` e `.htaccess` são idênticos em `copi-core-v2` e `feat/copi-floc-module`; no `deploy.yml` só três acréscimos de `copi-floc.owl copi-floc.ttl` (no `git add`, nos assets do release e na cópia para `copi-stage/`) são do módulo, e o resto do diff reverteria correções do v2; a seção do `README.md` descreve o modelo antigo e precisa ser reescrita. Também ficaram de fora `PIPELINE.md`, `.gitignore` e `docs/copi-floc.html` (gerado; `gen_floc_docs.py` foi trazido e não rodado), que não estavam em nenhuma das listas do pedido.

## 2. O que continua aberto

- **Spike não encontrado.** `../../tese/material/2026-11-27-spike-funcao-exigida/` não existe (procurei no disco inteiro). O teste 3 foi montado pela descrição do pedido e não reproduz o README.
- **Componente gerado por lista**: 21 classes (eram 3 até a944c28: separating, storing, sensing; as outras 18 são as funções exigidas pelas posições do dataset tep3). A lista é versionada em `scripts/floc_function_specs.tsv`, uma função por linha com rótulo e motivo; `make floc-functions` sem argumento a lê e reproduz o componente commitado byte a byte, e `make floc-functions-check`, que entrou na suíte, falha quando os dois divergem (938126e). O gerador cobre as 59 classes de função do copi-core v2 e, desde a terceira rodada, funções do copi-vocab e do copi-enriched. Fica de fora da lista, de propósito, `COPI_0000537` (fluid transport function), exigida pelas posições de bomba do tep3: não descende da raiz `COPI_0001012` e o gerador a recusa.
- `docs/copi-floc.html` não foi regenerado; publicação e README ficam para depois.

## 3. Termo a termo

| IRI (COPI_) | Rótulo antigo | Rótulo novo | O que mudou no axioma |
|---|---|---|---|
| 0009001 | functional location | installation site | + `0009034 some 0009009` (pelo menos uma especificação; era "exatamente uma" até a correção de 2026-12-01); definição sem a hierarquia; `adaptedFrom` sem a citação, com TODO |
| 0009002 | plant site | plant-level specification | subclasse de `0009009` em vez de `0009001` |
| 0009003 | system site | system-level specification | subclasse de `0009009`; `0009021 some 0009002` mantida |
| 0009004 | subsystem site | subsystem-level specification | subclasse de `0009009`; `0009021 some 0009003` mantida |
| 0009005 | equipment unit site | equipment-unit-level specification | subclasse de `0009009`; `0009021 some 0009004` mantida |
| 0009006 | maintainable item site | maintainable-item-level specification | subclasse de `0009009`; `0009021 some 0009005` mantida; disjunção das cinco mantida |
| 0009007 | functional location code | igual | superclasse `iof:Identifier` (era `PhysicalLocationIdentifier`); exatamente 1 `0009023` para `0009009` |
| 0009008 | equipment tag | igual | superclasse `iof:Identifier`; exatamente 1 `0009024` para `0009009` |
| 0009009 | functional location specification | igual; + altLabel "functional location" | sem mudança lógica; axiomas semiformal e FOL acrescentados; notas sobre a função exigida |
| 0009010 | installation period | igual | sem mudança (textos: "installation site") |
| 0009020 | has boundary determined by | igual | sem mudança |
| 0009021 | part of system site | functional subdivision of | domínio e imagem `0009009`; removido `subPropertyOf BFO_0000176`; continua transitiva |
| 0009022 | has system site part | has functional subdivision | inversa de `0009021`, sem mudança |
| 0009023 | identifies | designates specification by code | imagem `0009009` |
| 0009024 | identifies location | designates specification by tag | imagem `0009009` |
| 0009025 | location identified by | designated by tag | sem axioma próprio; pela inversa, parte da especificação |
| 0009026 | has tag | — (aposentado em 2026-12-01) | termo removido; a cadeia de propriedades não tinha tempo; virou consulta |
| 0009027 | installed at | installed at some time at | sem mudança lógica: continua derivada pela cadeia `inversa(0009031) ∘ 0009032`, subpropriedade de `BFO_0000171` |
| 0009028 | specifies location | specifies site | `subPropertyOf iof:prescribes` (era `isAbout`); + `inverseOf 0009034` |
| 0009029, 0009030 | (aposentados) | — | continuam aposentados, não reutilizados |
| 0009031 | installation of | igual | sem mudança |
| 0009032 | installation site | has installation site | sem mudança |
| 0009033 | expects item type | igual | domínio `0009009` (era `0009001`); sem imagem, valor é classe usada como indivíduo |
| 0009034 | — (novo) | specified by | sítio → especificação; `subPropertyOf iof:prescribedBy`; inversa de `0009028` |
| 0009040, 0009041, 0009042 | has coordinate X / Y / Z | iguais | sem mudança |
| 0009043, 0009044 | installed date, removed date | iguais | sem mudança |
| 0009050 | — (novo) | required function kind | propriedade de anotação, classe de especificação → classe de função |
| 0009011 | — (novo, lifecycle) | position status period | `⊑ bfo:process`; exatamente 1 `0009035` para `0009009` |
| 0009012, 0009013, 0009014 | — (novos, lifecycle) | planned period, in-service period, out-of-service period | subclasses de `0009011`, disjuntas |
| 0009035 | — (novo, lifecycle) | status period of | funcional; `subPropertyOf BFO_0000057`; período → especificação |
| 0009036, 0009037 | — (novos, lifecycle) | supersedes, superseded by | entre duas `0009009`; inversas |
| 0009045, 0009046 | — (novos, lifecycle) | status start date, status end date | funcionais, `xsd:dateTime`, domínio `0009011` |

IDs novos no bloco: 11. Fora do bloco, gerados: 21 classes, de COPI_0010025 a COPI_0011055 (as três primeiras foram COPI_0011021, COPI_0011033 e COPI_0011035; a lista completa está em `scripts/floc_function_specs.tsv`). Aposentados: 0009026, 0009029, 0009030. Livres no bloco: 0009015–19, 0009038–39, 0009047–49, 0009051–99 (59).

## 4. Verificações

Comando, a partir de `src/ontology` (no ODK: `make test-floc`):

```
ROBOT="java -Dhttp.proxyHost=127.0.0.1 -Dhttp.proxyPort=9 -Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=9 -jar ../../../ODP-FunctionalLocations/robot.jar --catalog catalog-v001.xml" sh test/floc/run-tests.sh
```

ROBOT 1.9.10, HermiT. Os proxies mortos impedem qualquer acesso à rede: a execução de 2026-12-01 é offline, sobre os arquivos commitados. Resultado da última execução, sobre os arquivos commitados em 938126e: 42 verificações, 42 PASS (eram 41 até a944c28; a 42ª é a da lista versionada, linha 10 da tabela).

| # | Verificação | Resultado |
|---|---|---|
| 1 | Perfil OWL 2 DL e HermiT: copi-floc; + lifecycle; + copi-core-v2; + funções geradas | 8/8 PASS: no perfil, consistente, zero classes insatisfazíveis |
| 2 | Fase de projeto | PASS: consistente; a posição tem código, tag, pai e período planned; zero indivíduos `bfo:Site` e zero `iof:PhysicalLocationIdentifier` depois do raciocínio |
| 3 | Função exigida | PASS: o artefato é inferido portador de storing function; o artefato declarado sem a função torna a ontologia inconsistente |
| 4 | Armadilha | PASS: sítio ligado por `0009034` e declarado não portador de função continua consistente e não é classificado como portador |
| 5 | Ciclo de vida | PASS: quatro posições, consistente; sem ocupante (consulta do núcleo) = {B, C}; vazia = {C, no sítio C}; fora de serviço hoje = {B com sucessora C, D sem sucessora}; substituída = {B, por C}; recomissionada = {A, 2021} |
| 9 | Consultas de competência e SSSOM | PASS: conjunto de dados consistente; cq1, cq3, cq4, cq5, cq6 e cq7 devolvem as linhas esperadas (CQ2 fica para as pontes de observação e de manutenção). SSSOM: 46 linhas, os 44 termos do v0.8 cobertos |
| 6 | Um sítio, duas especificações (novo) | PASS: duas especificações declaradas diferentes, a segunda substituindo a primeira, o mesmo sítio ligado às duas, períodos de status coerentes: consistente; o sítio tem as duas; "em serviço neste sítio hoje" devolve só a segunda. Com a restrição antiga ("exatamente uma") o mesmo arquivo é inconsistente (conferido contra a versão anterior do `copi-floc.ttl`) |
| 7 | Tag de um artefato num instante (novo) | PASS: um artefato que muda de posição e um sítio cuja especificação é substituída: consistente; `t7-tag-at-instant.rq` devolve, em quatro instantes, bomba A: P-101, nenhuma, P-205, P-205; bomba B: nenhuma, P-101, P-101, P-101A; nenhuma combinação de artefato e instante tem mais de uma tag; `installed at some time at` sai derivada dos períodos: bomba A nos sítios 1 e 2, bomba B no sítio 1, sem nenhuma asserção |
| 8 | IDs gerados | PASS: `test/floc/check_generated_ids.py` confere que cada classe gerada é função + 10000, está em 10000–19999, não aparece em outro componente nem no `copi-iri-map.tsv`, e que nenhum outro arquivo usa a faixa. Autoteste: trocando um ID gerado por `COPI_0001040` o script sai com erro e aponta `copi-enriched.owl` e `copi-core-v2.ttl`. Gerador em outros componentes: especificações para `COPI_0000025` (copi-vocab), `COPI_0000197` (copi-enriched) e `COPI_0001033` geradas fora da árvore, com a mesma regra de ID e sem colisão; no perfil DL e consistentes com core v2, vocab e enriched carregados; `COPI_0000016` (não é função) é recusada |
| 10 | Lista versionada das funções (novo, 938126e) | PASS: `make floc-functions-check` roda o gerador sobre `scripts/floc_function_specs.tsv` e compara com `components/copi-floc-functions.ttl`: idênticos byte a byte. Conferido também que, tirando uma linha da lista, o alvo sai com erro (rodado direto no alvo, fora da suíte). O gerador recusa linha malformada, motivo vazio, ID repetido e rótulo diferente do das fontes |

A combinação com o copi-core-v2 segue a receita do `README-v2.md` (core v2 e copi-vocab sem `owl:imports`, mirrors juntados à mão), sem o `ro-extracted.owl`, que não existe nesta máquina; o perfil DL passou mesmo assim.

Mutações feitas em 2026-11-27 para confirmar que os testes falham quando devem (com rede, antes do mirror): a consulta do teste 2 sobre o grafo do teste 5 devolve os 3 sítios; trocando `0009034` por `iof:satisfiesRequirement` no teste 4 a ontologia fica inconsistente e, sem a declaração negativa, o sítio é classificado como portador de função.

Limite conhecido: o ROBOT materializa só os tipos diretos dos indivíduos. As consultas dos testes 3 e 4 conferem o tipo direto nas classes-sonda e passam; a do teste 2 já usa `rdf:type/rdfs:subClassOf*`.

## 5. Para revisão do autor

1. **Parte removida.** `0009021` deixou de ser subpropriedade de `BFO_0000176`. A justificativa no explanatoryNote é redação minha.
2. **`0009034` (specified by) e `iof:prescribedBy`.** Verificado no IOF Core 202603: domínio `bfo:entity`, imagem `InformationContentEntity`, inversa `prescribes ⊑ isAbout`: serve. A definição do IOF fala em a entidade de informação servir de "modelo" para um continuante, o que é discutível para um sítio. Declarei `0009034` inversa de `0009028`, que não estava no pedido.
3. **Rótulos de nível e bloco de IDs**: decididos (seção 1). As definições novas das cinco classes são redação minha sobre as do rascunho; os rótulos antigos não ficaram como rótulo alternativo, porque diziam "site".
4. **Consequências da decisão E:** `0009032` foi renomeada porque teria o mesmo rótulo da classe `0009001`. A cadeia de `has tag` e os rótulos com "location" foram resolvidos pelo autor em 2026-12-01 (seção 10). O inverso `0009025` foi renomeado para acompanhar `0009024`; o rótulo final, "designated by tag", é do autor.
5. **`0009033` (expects item type)**: domínio passado para a especificação em 2026-12-01, por decisão do autor; o mecanismo não mudou (seção 11).
6. **"Próximo ID livre"**: segui as subfaixas do rascunho (classes 01–19, propriedades de objeto 20–39, de dados 40–49) e abri 0009050 para anotação. O lifecycle usa o mesmo bloco.
7. **Datas do status**: `0009043`/`0009044` não foram reutilizadas (o domínio delas faria de um período de status um período de instalação); criei `0009045`/`0009046` no mesmo padrão.
8. **Sítio e especificação**: corrigido em 2026-12-01 a pedido do autor. O sítio tem pelo menos uma especificação; "uma só em vigor de cada vez" é leitura do ciclo de vida, por consulta (teste 6).
9. **Leituras das consultas de ciclo de vida**: substituídas pelas definições do autor em 2026-12-01 (seção 11).
10. **Componente gerado** não importa o copi-core: `copi:copi-core` resolve, pelo catálogo, para o arquivo congelado. Ele só declara as classes de função que usa.
11. O lifecycle entrou só no catálogo, não em `copi-edit.owl`, `copi-odk.yaml` nem `OTHER_SRC`.
12. `owl:versionIRI`: resolvido (seção 11).
13. **Autor e committer dos commits**: resolvido, ver seção 9.

## 6. Conferências pedidas em 2026-12-01

**a. `adaptedFrom` das classes de nível.** Mantidos, iguais aos do rascunho: `0009002` nível 4 (plant/unit), `0009003` nível 5 (section/system), `0009005` nível 6 (equipment class/unit), `0009006` nível 8 (component/maintainable item). `0009004` não tem `adaptedFrom`, como no rascunho, e mantém a nota de que nenhum nível da ISO 14224 lhe corresponde. Nada a repor.

**b. `0009028` e `0009034` lado a lado.**

| | COPI_0009028 specifies site (era "specifies location") | COPI_0009034 specified by |
|---|---|---|
| Domínio | `0009009` especificação (nível 1) | `0009001` sítio (nível 2) |
| Imagem | `0009001` sítio (nível 2) | `0009009` especificação (nível 1) |
| Pai | `iof:prescribes` (era `iof:isAbout` até 2026-12-01) | `iof:prescribedBy` |
| Inversa | `0009034` | (declarada em `0009028`) |
| Funcional | não | não |
| Restrição de classe | nenhuma: uma especificação pode não ter sítio | `0009001 ⊑ 0009034 some 0009009` |

Coerentes com os três níveis: a mesma ligação lida nos dois sentidos, sempre entre nível 1 e nível 2. Os dois pontos que levantei aqui (pai asserido e "location" no rótulo) foram resolvidos na seção 10.

**c. Teste de colisão de IDs gerados.** Não existia além de uma checagem do gerador contra as classes de função. Acrescentado (verificação 7).

**d. AnnotationVocabulary.**
- Entrou num commit só dele e da entrada do catálogo (hoje b4dfd7f), cuja mensagem não traz a URL nem o SHA-256; a proveniência está no commit a31baba, num comentário ao lado da entrada do catálogo e aqui. A mensagem de a31baba cita o hash antigo do primeiro (a0c5a85), que deixou de existir com a reescrita do committer: as mensagens não foram alteradas.
- URL versionada: `https://spec.industrialontologies.org/ontology/202603/core/meta/AnnotationVocabulary/` (Accept: application/rdf+xml), baixado em 2026-12-01, 41274 bytes.
- SHA-256: `26342082a23e629ea27777543b2e400fcd4feee8d6be22dedc72969917b01c00`.
- **Pastas apagadas pelo ODK.** `make clean` (Makefile, linhas 685–690) esvazia `mirror/`, `tmp/` e `target/` e remove os produtos de release; `refresh-imports` chama `clean`. `imports/` é reescrita arquivo a arquivo, não esvaziada.
- **Solução adotada (2026-12-01, a pedido do autor):** o arquivo foi movido para `src/ontology/vendor/iof-annotation-vocabulary.rdf` (nome proposto por mim; a pasta não é citada no Makefile nem está no `.gitignore`) e o catálogo aponta para lá. O ODK não foi alterado.
- **Conferido num clone do repositório:** depois de `make clean`, `mirror/` fica vazia e `vendor/iof-annotation-vocabulary.rdf` continua lá, com o mesmo SHA-256. Nesse estado a suíte não roda (33 FAIL), porque `mirror/bfo.owl` e `mirror/iof-core.owl` também foram apagados: esses dois são do ODK, que os regenera pelos alvos `mirror-bfo` e `mirror-iof-core`, com rede. Repostos os dois (no clone, por `git checkout -- mirror`), a suíte passa offline: 34 de 34. Ou seja, o arquivo que acrescentei não some mais; a suíte offline continua dependendo de os dois mirrors do ODK estarem presentes, como já dependia.

## 7. Faixas de ID e o alocador do editor

As faixas estão num lugar só: `src/ontology/ID-RANGES.md` (core v2 1000–1096; módulo 9001–9099; geradas 10000–19999; aposentados 9029 e 9030). Não subdividi o `copi-idranges.owl`: ele declara uma faixa única (1–99999) e é validado pelo `dicer-cli` no alvo `validate_idranges`, que não posso rodar aqui.

Leitura do `../COPIeditor` (nada alterado lá; branch `odr-024-026` em d3c97b9, `scripts/regen_enriched_owl.py` sem modificações locais):

- **Como aloca.** `allocate_missing_iris` (linhas 185–265): `used` são os números do mapa (245); `taken = used | PROTECTED_EXTRA | declared_copi_numbers()` (249); começa em `max(used) + 1` (250) e pula o que está em `taken` (253–254).
- **Pula o bloco 1000 da core v2: sim.** `PROTECTED_EXTRA` (66–67) contém `range(1000, 1097)`, e `declared_copi_numbers()` (268–280) soma os números declarados em `DECLARING_MODULES`.
- **Não respeita 9001–9099 nem 10000–19999.** `DECLARING_MODULES` (40–44) lista só `copi-core.ttl`, `copi-vocab.ttl` e `copi-core-v2.ttl` de `enrichment/ontologies/copi-context/`; nenhuma constante cita as duas faixas e não há limite superior.
- **Distância.** O maior número que encontrei no mapa do editor é 808 (795 IDs distintos), não 862: confira se o 862 está noutro branch ou noutra cópia. A partir de 809, pulando 1000–1096, o alocador chega a 9001 depois de cerca de 8.090 alocações. Uma rodada que aloque centenas de IRIs atravessa o bloco 1000 sem colidir e fica longe do 9001.
- **Fragilidades.** A proteção do bloco 1000 depende de uma constante escrita à mão, que precisa acompanhar a core v2 se ela passar de 1096 (a leitura de `copi-core-v2.ttl` cobre isso só enquanto a cópia em `copi-context/` estiver atualizada). O `copi-iri-map.tsv` deste repositório (`src/ontology/`, maior ID 385) está atrás do do editor (449 IDs a menos).

## 8. Para o fechamento da 1.0

1. Incluir `copi-floc`, `copi-floc-lifecycle` e `copi-floc-functions` no deploy, sobre o `deploy.yml` da v2. Hoje só o `copi-floc` tem alvos de publicação em `copi.Makefile` (`MODULE_PRODUCTS`); o lifecycle e o componente gerado não têm, nem estão em `copi-edit.owl`, `copi-odk.yaml` ou `OTHER_SRC`.
2. Escrever a seção do README para os três níveis.
3. Fixar a fonte do `adaptedFrom` de `COPI_0009001` (TODO no arquivo: ISO 14224:2016, termo 3.91 e nota 3).
4. `COPI_0009033` (expects item type) é candidata ao mesmo padrão da função exigida: restrição universal sobre `iof:requirementSatisfiedBy`, com a classe de equipamento no lugar da função. Hoje aponta para uma classe usada como indivíduo, sem força lógica.
5. Decorrentes das revisões: regenerar `docs/copi-floc.html`; decidir se o alocador do editor passa a conhecer 9001–9099 e 10000–19999.
6. Trocar os códigos de exemplo herdados do ODP (o código de local de instalação `30234.FSFS`, que está em `components/copi-floc.ttl`, `test/floc/cq/cq1.rq` e `test/floc/cq/data.ttl`, e os demais códigos e tags de exemplo do mesmo conjunto, com os resultados esperados que dependerem deles) por códigos no estilo do dataset tep3 (`1000.U100.A.01.001`, tag `R-101`), para os exemplos do módulo e o dataset de validação não divergirem. São exemplos sintéticos, já publicados no ODP e no branch `feat/copi-floc-module`; a troca é de consistência, não de sigilo.

## 9. Autor e committer dos commits

Com a autorização do autor, em duas passagens de `git filter-branch --env-filter` sobre `copi-core-v2..feat/copi-floc-v1`: primeiro só o nome do autor dos 19 commits iniciais, de "Nicolau Santos" para "n0santos"; depois o nome do committer nos mesmos 19, que ainda era "Nicolau Santos". O `user.name` deste repositório é `n0santos`. Em cada passagem conferi, commit a commit, árvore, datas de autor e de committer e mensagens: idênticas antes e depois. Árvore da ponta na segunda passagem: `80e60e8ad73aa98509b9a20a9732a858844479a2` antes e depois, `git diff` vazio entre 6d98467 (antiga) e 3d192f1 (nova). `refs/original/refs/heads/feat/copi-floc-v1` foi apagada. Todos os commits do branch têm hoje autor e committer n0santos.

## 10. Segunda rodada de 2026-12-01

**`has tag` (COPI_0009026): aposentado.** A cadeia de propriedades foi removida, como pedido. Entre manter a propriedade sem a cadeia e aposentar o ID, escolhi aposentar: sem a cadeia ela seria uma asserção artefato–tag sem tempo, com o mesmo defeito (o artefato que mudou de posição acumularia tags), e a sua definição em FOL era um "se e somente se" que deixaria de valer. O ID não é reutilizado; está na lista de aposentados do cabeçalho e do `ID-RANGES.md`, e no SSSOM `fl:hasTag` aponta para `sssom:NoTermFound` com o motivo. `COPI_0009025` (inversa de `0009024`) ficou, embora só fosse usada na cadeia.

A consulta "tag de um artefato num instante" está em `src/ontology/test/floc/t7-tag-at-instant.rq` e é citada na usageNote de equipment tag: o período de instalação que contém o instante dá o sítio; das especificações do sítio, a que tem período em serviço contendo o instante; a tag que a designa. Os períodos são lidos como [início, fim). Precisa do copi-floc-lifecycle.

**Rótulos, antes e depois.**

| IRI | Antes | Depois | pt-br | Axioma |
|---|---|---|---|---|
| COPI_0009028 | specifies location | specifies site | especifica sítio | `subPropertyOf iof:prescribes` no lugar de `iof:isAbout`. Verificado: `prescribes` tem domínio `InformationContentEntity` e imagem `bfo:entity`, servem |
| COPI_0009023 | identifies | designates specification by code | designa especificação por código | sem mudança |
| COPI_0009024 | identifies location | designates specification by tag | designa especificação por tag | sem mudança |
| COPI_0009025 | location identified by | designated by tag | designada por tag | sem mudança (inversa de `0009024`; rótulo fixado pelo autor na terceira rodada) |

**`COPI_0009023` e `COPI_0009024`.** Levei ao autor que "identifies" ficara desalinhada de "designates specification". Decisão dele: mesmo verbo nas duas, com complemento simétrico ("by code", "by tag"), porque são a mesma relação sob `iof:designates` e só diferem no tipo de identificador do domínio. Gravado, com os axiomas semiformais e em FOL, as notas e o SSSOM; a suíte passou de novo (34 de 34, offline).

## 11. Terceira rodada de 2026-12-01

**Consultas de ciclo de vida, pelas definições do autor.**

| Consulta | Arquivo | Definição | Resultado no teste 5 |
|---|---|---|---|
| Sem ocupante (núcleo, sem lifecycle) | `t5-unoccupied.rq` | tem sítio e nenhuma instalação aberta | B, C |
| Vazia | `t5-empty.rq` | período in-service aberto, tem sítio, e o sítio não tem instalação aberta | C |
| Fora de serviço hoje | `t5-out-of-service.rq` | período out-of-service aberto; sucessora opcional | B (sucessora C), D (sem) |
| Substituída | `t5-superseded.rq` | tem superseded by | B, por C |
| Recomissionada | `t5-recommissioned.rq` | sem mudança | A |

"Descomissionada em definitivo" saiu. O teste ganhou a posição D (fora de serviço, sem sucessora e sem sítio). A nota do installation period diz que o núcleo só sabe "sem ocupante" e que distinguir vazia de fora de serviço exige o lifecycle. Na primeira execução as duas consultas com `superseded by` devolveram B duas vezes: o raciocinador materializa a inversa e o caminho alternativo que escrevi casava nos dois sentidos. Era defeito da minha consulta; acrescentei `DISTINCT`.

**`COPI_0009033` (expects item type).** Domínio passado do sítio para a especificação. Como está axiomatizada: propriedade de objeto com domínio e sem imagem, cujo valor é o IRI de uma classe usado como indivíduo (punning); não tem força lógica. O mecanismo não foi mudado; a candidatura ao padrão da função exigida está na seção 8.

**`COPI_0009027` (installed at).** O que ela é: derivada pela cadeia `inversa(installation of) ∘ has installation site`, subpropriedade de `BFO_0000171`; nada no OWL impede afirmá-la à mão. Sem uso neste repositório depois da saída de `has tag`. Propus manter com rótulo novo ou aposentar; decisão do autor: manter, com o rótulo "installed at some time at" / "instalado em algum momento em", derivada só pela cadeia, com a nota de que não deve ser afirmada à mão e de que "onde o artefato está agora" é consulta sobre o período de instalação aberto. O teste 7 confere a derivação.

**Gerador.** Aceita classes de função de qualquer componente: lê core v2, copi-vocab e copi-enriched juntos, e uma classe é função quando alcança `COPI_0001012` por `subClassOf` nomeados (uma função do vocab qualifica pelo pai que o core v2 lhe dá). Mesma regra de ID. Nada foi gerado além das três classes; o componente só ganhou o `versionIRI` e o cabeçalho novo. Testado na suíte com uma função do copi-vocab e uma do copi-enriched (verificação 8).

**Miúdos.** `COPI_0009025` é "designated by tag" / "designada por tag". `owl:versionIRI`: `releases/2026-12-01/copi-floc`, e o mesmo padrão em copi-floc-lifecycle e copi-floc-functions, que não tinham. Segui a convenção de data dos outros componentes (`releases/AAAA-MM-DD/…`), não o número da versão; o `versionInfo` continua "1.0.0-rc.1". Se a intenção era o número no IRI, é uma troca de três linhas.

## 12. Pontes opcionais (2026-12-02)

Depois do rc.1 entraram duas pontes opcionais, que nenhum módulo do rc.1 importa: `copi-floc-observation` (com o arquivo de alinhamento `copi-floc-observation-alignment`, SOSA e IAO) e `copi-floc-maintenance` (com a IOF Maintenance 202603 em `vendor/`). IDs no bloco novo `COPI_0009101–COPI_0009199` (`ID-RANGES.md`). A suíte ganhou as seções 10 (observação), 11 (manutenção) e 12 (tudo junto e IDs das pontes), e o mapa SSSOM passou a apontar os termos de observação e de manutenção do ODP v0.8 para as pontes. Termos criados, o que foi reusado, verificações e pontos para leitura do autor estão em `docs/copi-floc-pontes-relatorio.md`.

Ajuste posterior, no mesmo dia: na leitura SOSA a feição de interesse da vazão passou a ser o corpo de fluido que participa do escoamento, o processo com vazão observada tem algum corpo de fluido como participante, a ponte repete que porção de fluido é entidade material, "toda feição de interesse é material" é verificado por consulta, e a característica de vazão ganhou nota de escopo (seções 8 e 9 do relatório das pontes; suíte em 77 verificações).

Com a cópia local da IOF Maintenance, um item que a seção seguinte dava como não conferido passou a verificado: `MaintenanceState ⊑ MaterialState`, definido como estado do item ("stasis … of the participating item"), como a nota do `position status period` afirma.

## 13. Verificado × inferido

**Verificado** (rodado ou lido): os resultados da seção 4; domínios e imagens de `prescribedBy`, `designates` (funcional), `requirementSatisfiedBy`, `has participant`; `iof:MaterialState ⊑ bfo:process`; `PhysicalLocationIdentifier ≡ Identifier ⊓ designates some Site`; a frase atribuída à ISO 14224 aparece neste repositório só em `feat/copi-floc-module` (`copi-floc.ttl`, `docs/copi-floc.html`) e em `src/ontology/tmp/reasoned-copi.owl`, e no repositório vizinho em `ODP-FunctionalLocations/functional-location.ttl:516`, `odp-fl-public-v0.7.ttl:537`, `docs/ontology.ttl` e `docs/ontology.owl`.

**Inferido ou tomado do pedido, não conferido:** que a ISO 14224:2016 define "tag number" em 3.91 com a nota 3; que a especificação de um sítio passa a ser `DirectiveInformationContentEntity` (decorre do axioma do IOF, não consultei); o comportamento do alvo `make test-floc` dentro do contêiner ODK e do alvo `guards` com o copi-floc registrado.
