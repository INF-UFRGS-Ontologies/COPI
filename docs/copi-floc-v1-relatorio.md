# copi-floc 1.0.0-rc.1 — relatório (2026-11-27, fechado em 2026-12-01)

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
- **Componente gerado parcial**, como pedido: 3 das 59 classes de função (separating, storing, sensing).
- `docs/copi-floc.html` não foi regenerado; publicação e README ficam para depois.

## 3. Termo a termo

| IRI (COPI_) | Rótulo antigo | Rótulo novo | O que mudou no axioma |
|---|---|---|---|
| 0009001 | functional location | installation site | + exatamente 1 `0009034` para `0009009`; definição sem a hierarquia; `adaptedFrom` sem a citação, com TODO |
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

IDs novos no bloco: 11. Fora do bloco, gerados: COPI_0011021, COPI_0011033, COPI_0011035. Aposentados: 0009029, 0009030. Livres no bloco: 0009015–19, 0009038–39, 0009047–49, 0009051–99 (59).

## 4. Verificações

Comando, a partir de `src/ontology` (no ODK: `make test-floc`):

```
ROBOT="java -Dhttp.proxyHost=127.0.0.1 -Dhttp.proxyPort=9 -Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=9 -jar ../../../ODP-FunctionalLocations/robot.jar --catalog catalog-v001.xml" sh test/floc/run-tests.sh
```

ROBOT 1.9.10, HermiT. Os proxies mortos impedem qualquer acesso à rede: a execução de 2026-12-01 é offline, sobre os arquivos commitados. Resultado: 27 verificações, 27 PASS.

| # | Verificação | Resultado |
|---|---|---|
| 1 | Perfil OWL 2 DL e HermiT: copi-floc; + lifecycle; + copi-core-v2; + funções geradas | 8/8 PASS: no perfil, consistente, zero classes insatisfazíveis |
| 2 | Fase de projeto | PASS: consistente; a posição tem código, tag, pai e período planned; zero indivíduos `bfo:Site` e zero `iof:PhysicalLocationIdentifier` depois do raciocínio |
| 3 | Função exigida | PASS: o artefato é inferido portador de storing function; o artefato declarado sem a função torna a ontologia inconsistente |
| 4 | Armadilha | PASS: sítio ligado por `0009034` e declarado não portador de função continua consistente e não é classificado como portador |
| 5 | Ciclo de vida | PASS: consistente; vazia = {B, C}; descomissionada em definitivo = {B, substituída por C}; recomissionada = {A, 2021} |
| 6 | Consultas de competência e SSSOM | PASS: conjunto de dados consistente; cq1, cq3, cq4, cq5, cq6 e cq7 devolvem as linhas esperadas (CQ2 fica para as pontes de observação e de manutenção). SSSOM: 46 linhas, os 44 termos do v0.8 cobertos |

A combinação com o copi-core-v2 segue a receita do `README-v2.md` (core v2 e copi-vocab sem `owl:imports`, mirrors juntados à mão), sem o `ro-extracted.owl`, que não existe nesta máquina; o perfil DL passou mesmo assim.

Mutações feitas em 2026-11-27 para confirmar que os testes falham quando devem (com rede, antes do mirror): a consulta do teste 2 sobre o grafo do teste 5 devolve os 3 sítios; trocando `0009034` por `iof:satisfiesRequirement` no teste 4 a ontologia fica inconsistente e, sem a declaração negativa, o sítio é classificado como portador de função.

Limite conhecido: o ROBOT materializa só os tipos diretos dos indivíduos. As consultas dos testes 3 e 4 conferem o tipo direto nas classes-sonda e passam; a do teste 2 já usa `rdf:type/rdfs:subClassOf*`.

## 5. Para revisão do autor

1. **Parte removida.** `0009021` deixou de ser subpropriedade de `BFO_0000176`. A justificativa no explanatoryNote é redação minha.
2. **`0009034` (specified by) e `iof:prescribedBy`.** Verificado no IOF Core 202603: domínio `bfo:entity`, imagem `InformationContentEntity`, inversa `prescribes ⊑ isAbout`: serve. A definição do IOF fala em a entidade de informação servir de "modelo" para um continuante, o que é discutível para um sítio. Declarei `0009034` inversa de `0009028`, que não estava no pedido.
3. **Rótulos de nível e bloco de IDs**: decididos (seção 1). As definições novas das cinco classes são redação minha sobre as do rascunho; os rótulos antigos não ficaram como rótulo alternativo, porque diziam "site".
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
