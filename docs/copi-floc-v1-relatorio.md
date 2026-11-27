# copi-floc 1.0.0-rc.1 — relatório (2026-11-27)

Branch `feat/copi-floc-v1`, criado de `copi-core-v2`, 11 commits locais. Sem merge, rebase, push, release ou tag. `copi-core.ttl`, `copi-enriched.owl`, `copi-vocab.ttl` e `components/v2/` não foram tocados (`git diff copi-core-v2` vazio nesses caminhos).

**Estado: não fechado.** Quatro pontos esperam decisão do autor (seção 1) e o que depende deles está fora dos commits (seção 2).

## 1. Parado à espera do autor

1. **Rótulos das cinco classes de nível** (não gravados; só os axiomas mudaram).

   | IRI | Hoje | Proposta | Proposta pt-br |
   |---|---|---|---|
   | COPI_0009002 | plant site | plant position specification | especificação de posição de planta |
   | COPI_0009003 | system site | system position specification | especificação de posição de sistema |
   | COPI_0009004 | subsystem site | subsystem position specification | especificação de posição de subsistema |
   | COPI_0009005 | equipment unit site | equipment unit position specification | especificação de posição de unidade de equipamento |
   | COPI_0009006 | maintainable item site | maintainable item position specification | especificação de posição de item manutenível |

   As definições e os axiomas semiformais e em FOL dessas cinco classes ainda citam os rótulos antigos e "functional location": mudam junto com os rótulos.

2. **Bloco de IDs das classes geradas.** O copi-core-v2 declara 59 classes de função; o bloco 9001–9099 tem 59 livres e ficaria esgotado. Proposta: ID da classe gerada = ID da função + 10000 (função COPI_0001033 → COPI_0011033), faixa COPI_0010000–COPI_0019999, sem tabela de alocação. Alternativa: bloco sequencial COPI_0009100–COPI_0009299 com um TSV de alocação. Nenhum ID ≥ 10000 está em uso nos componentes. O gerador exige `--id-offset` e não tem padrão.

3. **deploy.yml, index.php, .htaccess, README.** Nada foi trazido.
   - `index.php` e `.htaccess`: idênticos em `copi-core-v2` e `feat/copi-floc-module`. Nada a fazer.
   - `deploy.yml`: o do `copi-core-v2` está à frente (scp/sftp no lugar da action node20, `.htaccess` fora do upload). Do branch do floc, só três acréscimos são do módulo: `copi-floc.owl copi-floc.ttl` no `git add`, nos assets do release e na cópia para `copi-stage/`. O resto do diff reverteria correções do v2.
   - `README.md`: o branch do floc acrescenta a seção "Functional location module" (≈40 linhas), que descreve o modelo antigo (sítio com hierarquia, identificadores que designam o sítio, PENDING 1 em aberto). Trazer exige reescrever.
   - Fora das duas listas do pedido, também não trazidos: `PIPELINE.md` (+18), `.gitignore` (+5) e `docs/copi-floc.html` (gerado; `gen_floc_docs.py` foi trazido e não rodado).

4. **Offline.** As verificações NÃO rodam totalmente offline: `mirror/iof-core.owl` importa `https://spec.industrialontologies.org/ontology/202603/core/meta/AnnotationVocabulary/`, que o catálogo não mapeia e que não existe em cópia local. Com proxy morto o ROBOT falha em "Could not load imported ontology". Os resultados da seção 4 foram obtidos com a rede disponível para esse único import. Ao constatar isso parei de rodar o raciocinador. Não alterei catálogo nem mirror.

5. **Spike não encontrado.** `../../tese/material/2026-11-27-spike-funcao-exigida/` não existe (procurei no disco inteiro). O teste 3 foi montado pela descrição do pedido, não reproduz o README.

## 2. Não commitado (depende do item 2)

`components/copi-floc-functions.ttl` (gerado com offset 10000 para storing, sensing e separating), `test/floc/t3-*`, `test/floc/t4-*`, `test/floc/cq/`. Faltam ainda: entrada do componente gerado no catálogo e alvo do Makefile para o gerador.

## 3. Termo a termo

| IRI (COPI_) | Rótulo antigo | Rótulo novo | O que mudou no axioma |
|---|---|---|---|
| 0009001 | functional location | installation site | + exatamente 1 `0009034` para `0009009`; definição sem a hierarquia; `adaptedFrom` sem a citação, com TODO |
| 0009002 | plant site | (pendente) | subclasse de `0009009` em vez de `0009001` |
| 0009003 | system site | (pendente) | subclasse de `0009009`; `0009021 some 0009002` mantida |
| 0009004 | subsystem site | (pendente) | subclasse de `0009009`; `0009021 some 0009003` mantida |
| 0009005 | equipment unit site | (pendente) | subclasse de `0009009`; `0009021 some 0009004` mantida |
| 0009006 | maintainable item site | (pendente) | subclasse de `0009009`; `0009021 some 0009005` mantida; disjunção das cinco mantida |
| 0009007 | functional location code | igual | superclasse `iof:Identifier` (era `PhysicalLocationIdentifier`); exatamente 1 `0009023` para `0009009` |
| 0009008 | equipment tag | igual | superclasse `iof:Identifier`; exatamente 1 `0009024` para `0009009` |
| 0009009 | functional location specification | igual; + altLabel "functional location" | sem mudança lógica; axiomas semiformal e FOL acrescentados; notas sobre a função exigida |
| 0009010 | installation period | igual | sem mudança (textos: "installation site") |
| 0009020 | has boundary determined by | igual | sem mudança |
| 0009021 | part of system site | functional subdivision of | domínio e imagem `0009009`; removido `subPropertyOf BFO_0000176`; continua transitiva |
| 0009022 | has system site part | has functional subdivision | inversa de `0009021`, sem mudança |
| 0009023 | identifies | igual | imagem `0009009` |
| 0009024 | identifies location | igual | imagem `0009009` |
| 0009025 | location identified by | igual | sem axioma próprio; pela inversa, parte da especificação |
| 0009026 | has tag | igual | cadeia `0009027 ∘ 0009034 ∘ 0009025` (era `0009027 ∘ 0009025`) |
| 0009027 | installed at | igual | sem mudança |
| 0009028 | specifies location | igual | + `inverseOf 0009034` |
| 0009029, 0009030 | (aposentados) | — | continuam aposentados, não reutilizados |
| 0009031 | installation of | igual | sem mudança |
| 0009032 | installation site | has installation site | sem mudança |
| 0009033 | expects item type | igual | sem mudança; nota de uso reescrita (a função exigida agora é slot próprio) |
| 0009034 | — (novo) | specified by | sítio → especificação; `subPropertyOf iof:prescribedBy`; inversa de `0009028` |
| 0009040, 0009041, 0009042 | has coordinate X / Y / Z | iguais | sem mudança |
| 0009043, 0009044 | installed date, removed date | iguais | sem mudança |
| 0009050 | — (novo) | required function kind | propriedade de anotação, classe de especificação → classe de função |
| 0009011 | — (novo, lifecycle) | position status period | `⊑ bfo:process`; exatamente 1 `0009035` para `0009009` |
| 0009012, 0009013, 0009014 | — (novos, lifecycle) | planned period, in-service period, out-of-service period | subclasses de `0009011`, disjuntas |
| 0009035 | — (novo, lifecycle) | status period of | funcional; `subPropertyOf BFO_0000057`; período → especificação |
| 0009036, 0009037 | — (novos, lifecycle) | supersedes, superseded by | entre duas `0009009`; inversas |
| 0009045, 0009046 | — (novos, lifecycle) | status start date, status end date | funcionais, `xsd:dateTime`, domínio `0009011` |

IDs novos: 11. Aposentados: 0009029, 0009030. Livres no bloco: 0009015–19, 0009038–39, 0009047–49, 0009051–99 (59).

## 4. Verificações

Comando: `cd src/ontology && ROBOT="java -jar ../../../ODP-FunctionalLocations/robot.jar --catalog catalog-v001.xml" sh test/floc/run-tests.sh` (ROBOT 1.9.10, HermiT; no ODK, `make test-floc`). Uma execução, com rede (item 4 acima), com os arquivos não commitados presentes.

| # | Verificação | Resultado |
|---|---|---|
| 1 | Perfil OWL 2 DL e HermiT: copi-floc; + lifecycle; + copi-core-v2; + funções geradas | 8/8 PASS: no perfil, consistente, zero classes insatisfazíveis |
| 2 | Fase de projeto | PASS: consistente; a posição tem código, tag, pai e período planned; zero indivíduos `bfo:Site` e zero `iof:PhysicalLocationIdentifier` |
| 3 | Função exigida | PASS: o artefato é inferido portador de storing function; o artefato declarado sem a função torna a ontologia inconsistente |
| 4 | Armadilha | PASS: sítio ligado por `0009034` e declarado não portador de função continua consistente e não é classificado como portador |
| 5 | Ciclo de vida | PASS: consistente; vazia = {B, C}; descomissionada em definitivo = {B, substituída por C}; recomissionada = {A, 2021} |
| 6 | Consultas de competência e SSSOM | SSSOM: 46 linhas, os 44 termos do v0.8 cobertos (commitado). CQs: escritas (cq1, cq3–cq7; CQ2 fica para as pontes) e conferidas só com rdflib, sem raciocinador; NÃO rodadas pelo ROBOT |

Mutações feitas para confirmar que os testes falham quando devem: a consulta do teste 2 sobre o grafo do teste 5 devolve os 3 sítios; trocando `0009034` por `iof:satisfiesRequirement` no teste 4 a ontologia fica inconsistente e, sem a declaração negativa, o sítio é classificado como portador.

Depois da última execução houve só o commit do cabeçalho (anotações e comentários), conferido por parse com rdflib, sem novo raciocínio.

## 5. Para revisão do autor

1. **Parte removida.** `0009021` deixou de ser subpropriedade de `BFO_0000176`. A justificativa no explanatoryNote é redação minha.
2. **`0009034` (specified by) e `iof:prescribedBy`.** Verificado no IOF Core 202603: domínio `bfo:entity`, imagem `InformationContentEntity`, inversa `prescribes ⊑ isAbout`: serve. A definição do IOF fala em a entidade de informação servir de "modelo" para um continuante, o que é discutível para um sítio. Declarei `0009034` inversa de `0009028`, que não estava no pedido.
3. Rótulos das classes de nível e bloco de IDs das geradas (seção 1).
4. **Consequências não pedidas da decisão E:** a cadeia de `has tag` passou pela especificação; `0009032` foi renomeada porque teria o mesmo rótulo da classe `0009001`; `identifies location` / `location identified by` mantêm "location" embora designem a especificação.
5. **`0009033` (expects item type)** continua com domínio no sítio; no modelo de três níveis talvez pertença à especificação.
6. **"Próximo ID livre"**: segui as subfaixas do rascunho (classes 01–19, propriedades de objeto 20–39, de dados 40–49) e abri 0009050 para anotação. O lifecycle usa o mesmo bloco.
7. **Datas do status**: `0009043`/`0009044` não foram reutilizadas (o domínio delas faria de um período de status um período de instalação); criei `0009045`/`0009046` no mesmo padrão.
8. **Sítio com exatamente uma especificação × supersedes**: quando uma posição substitui outra no mesmo lugar físico, o sítio antigo não pode passar à nova especificação; o teste usa um sítio novo.
9. **Leituras das consultas** "vazia" (tem sítio e nenhum período de instalação aberto) e "descomissionada em definitivo" (período out of service aberto e posição substituída) são minhas.
10. **Componente gerado** não importa o copi-core: `copi:copi-core` resolve, pelo catálogo, para o arquivo congelado. Ele só declara as classes de função. Cobertura: as 59 classes declaradas no core v2; funções de termo do vocab e do enriched ficam de fora.
11. O lifecycle entrou só no catálogo, não em `copi-edit.owl`, `copi-odk.yaml` nem `OTHER_SRC`.
12. `owl:versionIRI` do copi-floc ficou em 2026-09-10.
13. **Autor dos commits**: o git está configurado como "Nicolau Santos", não "n0santos". Usei o configurado.

## 6. Verificado × inferido

**Verificado** (rodado ou lido): os resultados da seção 4; domínios e imagens de `prescribedBy`, `designates` (funcional), `requirementSatisfiedBy`, `has participant`; `iof:MaterialState ⊑ bfo:process`; `PhysicalLocationIdentifier ≡ Identifier ⊓ designates some Site`; a frase atribuída à ISO 14224 aparece neste repositório só em `feat/copi-floc-module` (`copi-floc.ttl`, `docs/copi-floc.html`) e em `src/ontology/tmp/reasoned-copi.owl`, e no repositório vizinho em `ODP-FunctionalLocations/functional-location.ttl:516`, `odp-fl-public-v0.7.ttl:537`, `docs/ontology.ttl` e `docs/ontology.owl`.

**Inferido ou tomado do pedido, não conferido:** que a ISO 14224:2016 define "tag number" em 3.91 com a nota 3; o que a ontologia de manutenção do IOF chama de "maintenance state" (não há cópia local); que a especificação de um sítio passa a ser `DirectiveInformationContentEntity` (decorre do axioma do IOF, não consultei); o comportamento do alvo `make test-floc` dentro do contêiner ODK e do alvo `guards` com o copi-floc registrado.
