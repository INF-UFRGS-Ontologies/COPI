# copi-floc — pontes de observação e de manutenção (2026-12-02)

Branch `feat/copi-floc-v1`, só commits locais. Sem merge, push, release ou tag. `copi-core.ttl` não foi tocado; `copi-vocab.ttl`, `copi-enriched.owl`, `components/v2/`, tep3, COPIeditor e comparativo também não. As duas pontes são opcionais: nenhum módulo do rc.1 as importa.

| Arquivo | O que é | Importa |
|---|---|---|
| `components/copi-floc-observation.ttl` | ponte de observação | copi-floc |
| `components/copi-floc-observation-alignment.ttl` | alinhamento com SOSA e IAO; não cria termo COPI | copi-floc-observation |
| `components/copi-floc-maintenance.ttl` | ponte de manutenção | copi-floc, IOF Maintenance 202603 |
| `vendor/iof-maintenance.rdf` | IOF Maintenance 202603, cópia local | (IOF Core 202603) |

Versão das três ontologias novas: `0.1.0-draft`, `versionIRI` em `releases/2026-12-02/…`. Não usei "1.0.0-rc.1" porque elas não fizeram parte do rc.1; é uma linha por arquivo se você preferir outra coisa.

## 1. Termos criados

Bloco novo `COPI_0009101–COPI_0009199`, registrado em `src/ontology/ID-RANGES.md`: observação em 9101–9149, manutenção em 9151–9199, com subfaixas por tipo de termo. Todos os termos têm rótulo, definição, axioma semiformal e FOL em inglês e pt-br, e `isPrimitive` (as propriedades de dados, como no rc.1, só rótulo e definição).

### 1.1 Ponte de observação

| ID | Rótulo (en / pt-br) | Pai | Definição |
|---|---|---|---|
| `COPI_0009101` | fluid body / corpo de fluido | `bfo:material entity` | Uma entidade material formada pelo fluido contido num sítio de instalação, que persiste enquanto as porções de fluido que são suas partes se renovam, e que existe enquanto o sítio contém fluido. |
| `COPI_0009102` | measurement time series / série temporal de medições | `iof:InformationContentEntity` | Uma entidade de conteúdo informacional formada pelos valores, com marca de tempo, registrados para uma medição que uma posição exige, mantida como uma só série enquanto a posição exigir essa medição. |
| `COPI_0009103` | historian tag label / rótulo de tag do historiador | `iof:Identifier` | Um identificador sob o qual um historiador da planta armazena e recupera uma série temporal de medições. |
| `COPI_0009104` | flow rate characteristic / característica de vazão | `iof:ProcessCharacteristic` | Uma característica de processo de um processo de escoamento que ocorre num sítio de instalação: a quantidade de material que passa por uma seção transversal do sítio por unidade de tempo. |
| `COPI_0009120` | contained in site / contido no sítio | `bfo:located in` (BFO_0000171) | Relação de um corpo de fluido para o único sítio de instalação cujo fluido o forma. Funcional. |
| `COPI_0009121` | series about / série sobre | `iof:isAbout` | Relação de uma série temporal de medições para uma característica, qualidade ou característica de processo, cujos valores a série registra. |
| `COPI_0009122` | series prescribed by / série prescrita por | `iof:prescribedBy` | Relação de uma série temporal de medições para a única especificação do local de instalação da posição que exige a medição que a série registra. Funcional. |
| `COPI_0009140` | fluid body start date / data de início do corpo de fluido | (propriedade de dados, `xsd:dateTime`, funcional) | O instante em que o sítio passou a conter o fluido que forma o corpo de fluido. |
| `COPI_0009141` | fluid body end date / data de fim do corpo de fluido | (propriedade de dados, `xsd:dateTime`, funcional) | O instante em que o sítio deixou de conter fluido e o corpo de fluido deixou de existir. Sem valor, o corpo ainda existe. |

Axiomas de classe:

- `fluid body ⊑ material entity ⊓ ∃contained in site.installation site ⊓ ∃has continuant part.portion of fluid`, disjunta de `portion of fluid` (`COPI_0000037`) e de `iof:MaterialArtifact`.
- `measurement time series ⊑ ICE ⊓ ∃series about.(quality ⊔ process characteristic) ⊓ ∃series prescribed by.functional location specification`.
- `historian tag label ⊑ Identifier ⊓ ∃designates.measurement time series` (com `iof:designates`, que é funcional: um rótulo, uma série).
- `flow rate characteristic ⊑ ProcessCharacteristic ⊓ ∃processCharacteristicOf.(process ⊓ ∃occurs in.installation site)`.

A nota de escopo do fluid body cita a referência do BFO 2.0 (Smith et al., 26 de junho de 2015) e Brodaric, Hahmann e Gruninger (Applied Ontology 14(1), 1–42, 2019).

**Portador por grandeza**, como seis axiomas gerais de classe no fim do arquivo. "Observada" abaixo quer dizer: alguma série é sobre ela. Os axiomas só restringem características observadas; não dizem nada de uma qualidade do copi-vocab sobre a qual nenhuma série é.

| | Axioma | Em palavras |
|---|---|---|
| B1 | `quality ⊓ observada ⊑ ∃inheres in.(fluid body ⊔ portion of fluid ⊔ MaterialArtifact) ⊓ ∀inheres in.(o mesmo)` | toda qualidade observada tem portador, e ele é de um desses três tipos |
| B2 | `level ⊓ observada ⊑ ∀inheres in.fluid body` | nível é do corpo de fluido |
| B3 | `(pressure ⊔ temperature) ⊓ observada ⊑ ∀inheres in.(fluid body ⊔ MaterialArtifact)` | pressão e temperatura são do corpo de fluido, ou do artefato quando são grandeza do equipamento |
| B4 | `composition ⊓ observada ⊑ ∀inheres in.(portion of fluid ⊓ ∃continuant part of.fluid body)` | composição é da porção de fluido que é parte do corpo |
| B5 | `installation site ⊑ ∀bearer of.¬observada` | o sítio não porta característica observada nenhuma |
| B6 | `∃processCharacteristicOf⁻.(flow rate characteristic ⊓ observada) ⊑ ∃has participant.fluid body` | o processo cuja vazão é observada tem algum corpo de fluido como participante (seção 9) |

A vazão já nasce com portador pelo axioma da própria classe (`COPI_0009104`). A ponte repete um axioma do copi-vocab, `portion of fluid ⊑ bfo:material entity`, para valer sem ele (seção 9).

### 1.2 Ponte de manutenção

| ID | Rótulo (en / pt-br) | Pai | Definição |
|---|---|---|---|
| `COPI_0009151` | maintenance note / nota de manutenção (altLabel: maintenance notification) | `iof:InformationContentEntity` | Uma entidade de conteúdo informacional em que alguém registra uma condição encontrada, um pedido de manutenção ou o trabalho feito numa posição. |
| `COPI_0009170` | concerns position / refere-se à posição | `iof:isAbout` | Relação de um registro de ordem de manutenção ou de uma nota de manutenção para uma especificação do local de instalação a cuja posição o registro se refere. |
| `COPI_0009190` | maintenance start date / data de início da manutenção | (propriedade de dados, `xsd:dateTime`, funcional; domínio `iof:MaintenanceProcess`) | O instante em que o processo de manutenção começou. |
| `COPI_0009191` | maintenance end date / data de fim da manutenção | (idem) | O instante em que o processo de manutenção terminou. Sem valor, o processo continua. |
| `COPI_0009192` | record creation date / data de criação do registro | (propriedade de dados, `xsd:dateTime`, funcional; domínio ordem ou nota) | O instante em que o registro de ordem de manutenção foi aberto ou a nota de manutenção foi escrita. |

**Nota de manutenção: a IOF Maintenance 202603 não tem termo para ela.** A única classe de registro que ela declara é `MaintenanceWorkOrderRecord`. A nota é, portanto, uma classe da ponte (`COPI_0009151`), direto sob `InformationContentEntity`, com `∃concerns position.functional location specification`. Não a pus sob a ordem de manutenção porque a IOF define a ordem como o registro que descreve um processo de manutenção, e uma nota pode relatar uma condição sem que nada seja feito.

**Alinhamento de "required function"**: só anotação, sem axioma. `COPI_0009050` (required function kind) recebe, no arquivo da ponte, `rdfs:seeAlso iof:RequiredFunction` e uma `skos:scopeNote` em inglês e pt-br: a "required function" da IOF é função do item manutenível; no copi-floc o item que satisfaz a especificação porta a função exigida, e é essa função do item que a IOF chama de required function.

## 2. O que foi reusado, sem redefinir

- **IOF Maintenance 202603**: `MaintenanceProcess`, `MaintenanceActivity`, `MaintenanceWorkOrderRecord`, `MaintainableMaterialItem`, `RequiredFunction`. Arquivo em `src/ontology/vendor/iof-maintenance.rdf`, baixado em 2026-12-02 de `https://spec.industrialontologies.org/ontology/202603/maintenance/Maintenance/` (redireciona para o repositório `iofoundry/ontology`, tag `Release_202603`), SHA-256 `0c7bdada677221469e67a004c0e3fcca6e65f467bdf35cf9afdd1f109bc3ca5f`. Origem e hash estão no comentário do `catalog-v001.xml`, como no annotation vocabulary. O catálogo ganhou também o IRI versionado do IOF Core (`…/202603/core/Core/`), que a IOF Maintenance importa, apontando para o mesmo `mirror/iof-core.owl`.
- **IOF Core 202603**: `InformationContentEntity`, `Identifier`, `designates`, `isAbout`, `prescribedBy`, `describes`, `ProcessCharacteristic`, `processCharacteristicOf`, `MaterialArtifact`.
- **BFO 2020**: `material entity`, `quality`, `process`, `inheres in`/`bearer of`, `located in`, `has continuant part`/`continuant part of`, `occurs in`, `has participant`.
- **copi-vocab**, por IRI, declarados e não importados (como o copi-floc-functions faz com as funções): `portion of fluid` (`COPI_0000037`), `temperature` (52), `pressure` (53), `level` (55), `composition` (56).
- **SOSA (2017) e IAO**, só no arquivo de alinhamento, declarados e não importados: `sosa:Observation`, `FeatureOfInterest`, `ObservableProperty`, `Sensor`, `hasFeatureOfInterest`, `observedProperty`, `madeBySensor`; `IAO_0000584` (time sampled measurement data set), `IAO_0000136` (is about), `IAO_0000109`, `IAO_0020000`.
- **Padrão de manutenção, sem termo novo**: a atividade ocorre no sítio por `bfo:occurs in`; a ordem descreve a atividade por `iof:describes`. O participante não é afirmado: a IOF Maintenance já diz que todo processo de manutenção tem algum item manutenível como participante, e qual foi sai por consulta.

## 3. Alinhamento com SOSA e IAO

| SOSA / IAO | Na ponte | Como |
|---|---|---|
| `sosa:Observation` | um ato de medir (`iof:MeasurementProcess`) cujo resultado é um valor da série | só anotação (`skos:closeMatch`); a ponte não instancia valores, logo não instancia observações |
| `sosa:hasFeatureOfInterest`, `sosa:FeatureOfInterest` | uma entidade material: o portador da qualidade (corpo de fluido, porção de fluido ou artefato instalado); para a vazão, o corpo de fluido que participa do processo de escoamento | A4: quem porta qualidade observada é `FeatureOfInterest`; A6: o `fluid body` que participa de um processo cuja característica de vazão é observada é `FeatureOfInterest`. Que toda feição de interesse é material é verificado por consulta (`t10-foi-material.rq`), não afirmado |
| o sítio | **nunca** é feição de interesse | A1: `installation site ⊑ ¬FeatureOfInterest ⊓ ¬∃hasFeatureOfInterest⁻.⊤` |
| `sosa:observedProperty`, `sosa:ObservableProperty` | a característica (`series about`) | A3: característica observada é `ObservableProperty` |
| `sosa:madeBySensor`, `sosa:Sensor` | o instrumento instalado na posição de medição naquele instante | não afirmado; consulta `t10-sosa-view.rq` |
| `IAO_0000584` | `measurement time series` | A5: subclasse |
| `IAO_0000136` is about | `series about` | A5: subpropriedade |

Feição de interesse e sensor dependem do instante da observação; por isso saem de consulta (`test/floc/t10-sosa-view.rq`), como toda leitura no tempo do copi-floc.

## 4. Verificação

Suíte inteira rodada offline (`make test-floc`, aqui pelo `run-tests.sh` com proxy inválido para garantir que nada sai à rede): **77 de 77 verificações PASS, nenhuma falha, nenhuma pulada** (eram 42 antes das pontes; 29 vieram com as pontes e 6 com os ajustes das seções 8 e 9). As seções 1 a 9 são as do rc.1 e continuam passando; as seções 10 a 12 são novas.

### 4.1 Ponte de observação (seção 10, `test/floc/t10-*`)

Um vaso (V-101) e uma linha (L-104), seis posições de medição, seis séries.

| Exemplo pedido | Como está no teste | Resultado |
|---|---|---|
| Pressão num vaso | série de PT-101 sobre a pressão do corpo de fluido do sítio de V-101 | PASS |
| Nível | série de LT-101 sobre o nível do mesmo corpo de fluido | PASS |
| Analisador de composição | série de AT-101 sobre a composição de uma porção de fluido que é parte do corpo | PASS |
| Vazão numa linha | série de FT-104 sobre a característica de vazão do escoamento que ocorre no sítio de L-104 | PASS |
| Grandeza do equipamento | série de TT-101 sobre a temperatura de parede do vaso (artefato) | PASS |
| Sítio drenado e recarregado | dois corpos de fluido no sítio de V-101 (até 2026-06-01; desde 2026-06-15); a mesma série antes e depois; em 2026-06-05 não há corpo e a consulta não devolve linha | PASS |
| Troca de instrumento, uma série só | transmissor A até 2026-04-01, transmissor B depois; PT-101 tem 1 série e 2 instrumentos; o instrumento por instante sai dos períodos de instalação | PASS |
| Fase de projeto | PT-201 tem série e rótulo de historiador, sem sítio | PASS |

| Verificação | Resultado |
|---|---|
| Perfil OWL 2 DL e HermiT: a ponte sozinha; a ponte com o alinhamento | PASS (4) |
| HermiT nos exemplos | PASS |
| `t10-series-bearers.rq`: rótulo, posição, característica, portador, tipo do portador, sítio (8 linhas) | PASS |
| **Nenhuma característica sem portador**: `t10-no-bearer.rq`, consulta de violação de mundo fechado, sem linhas nos exemplos | PASS |
| Controle da anterior: `t10-bearerless.ttl` deixa uma pressão e uma vazão sem portador; a ontologia continua consistente (mundo aberto) e a consulta aponta as duas | PASS, depois de corrigir a consulta (ver abaixo) |
| Negativo: pressão afirmada como qualidade do sítio | inconsistente, como esperado |
| Negativo: nível afirmado como qualidade do vaso | inconsistente, como esperado |
| Alinhamento: exemplos consistentes; `t10-sosa-view.rq` (10 linhas em dois instantes); nenhum sítio é `FeatureOfInterest` e os portadores são (com controle) | PASS (3) |
| Negativo: observação com o sítio como feição de interesse | inconsistente, como esperado |
| **Toda feição de interesse é material**: `t10-foi-material.rq`, consulta de violação de mundo fechado, sem linhas nos exemplos, com a ponte e o alinhamento sozinhos | PASS |
| Controle da anterior: `t10-foi-not-material.ttl` dá o processo de escoamento como feição de interesse de uma observação; a ontologia continua consistente (nada o proíbe) e a consulta aponta `flow-1` | PASS (2) |
| **Nenhuma vazão observada sem corpo de fluido participante**: `t10-flow-no-body.rq`, mundo fechado, sem linhas nos exemplos | PASS |
| Controle da anterior: `t10-flow-no-body.ttl` traz um segundo escoamento com vazão observada e sem participante; consistente (mundo aberto) e a consulta aponta `flow-rate-2` de `flow-2` | PASS (2) |

**Um defeito encontrado pelo controle, na consulta e não no modelo.** Na primeira execução, `t10-no-bearer.rq` não apontou a pressão sem portador. O ramo "qualidade sem portador" só tinha `FILTER NOT EXISTS`, e em SPARQL um filtro só enxerga as variáveis ligadas no seu próprio grupo: sem o padrão `?s series about ?c` repetido dentro do ramo, o filtro nunca passava. Ou seja, a verificação "nenhuma característica sem portador" estava cega nesse ramo, e passava nos exemplos bons por isso. Repeti o padrão dentro do ramo; o controle agora aponta as duas características órfãs. O resultado que contrariou o esperado era da consulta; nenhum axioma foi mudado por causa dele.

### 4.2 Ponte de manutenção (seção 11, `test/floc/t11-*`)

Posição P-101A: bomba A instalada em 2026-01-05; nota em 2026-02-15; ordem aberta em 2026-02-20; atividade de troca em 2026-03-05 (A sai às 08:00, B entra às 14:00); atividade de alinhamento em 2026-03-10.

| Verificação | Resultado |
|---|---|
| Perfil OWL 2 DL e HermiT: a ponte com a IOF Maintenance 202603 | PASS (2) |
| HermiT no exemplo | PASS |
| `t11-item-maintained.rq`, qual item recebeu a manutenção: troca → bomba A e bomba B; alinhamento → bomba B | PASS |
| `t11-record-position-items.rq`, ordem aberta sobre posição cujo item foi trocado: ordem e nota ficam em P-101A; item na criação = bomba A; item hoje = bomba B | PASS |
| `t11-nothing-asserted-on-item.rq`: nenhuma atividade tem participante afirmado ou derivado; nenhum registro é sobre sítio ou artefato; controle: a ordem é inferida `isAbout` a posição | PASS |
| Negativo: ordem afirmada como referente ao sítio | inconsistente, como esperado |

### 4.3 Tudo junto e IDs (seção 12)

| Verificação | Resultado |
|---|---|
| copi-floc + lifecycle + functions + as duas pontes + alinhamento + copi-core v2 + copi-vocab + os dois conjuntos de exemplos: perfil DL e HermiT | PASS (2) |
| `test/floc/check_bridge_ids.py`: 14 IDs, cada um na subfaixa do seu tipo; nenhum ID de 9101–9199 em outro componente nem em `copi-iri-map.tsv`; o arquivo de alinhamento não declara termo COPI | PASS |
| Autoteste do script, fora da suíte, numa cópia: uma propriedade de dados renumerada para 9105 e um `COPI_0009151` declarado no copi-vocab | o script sai com erro e aponta os dois |

O que mudou no check: `test/floc/run-tests.sh` ganhou as seções 10, 11 e 12; `test/floc/check_bridge_ids.py` é novo; o comentário do alvo `test-floc` em `copi.Makefile` cita as pontes. O mapa `copi-floc-odp-map.sssom.tsv` foi atualizado: os nove termos do ODP v0.8 que estavam "left for the bridge" agora apontam para os termos das pontes (dois continuam sem contraparte: `fl:storedAt` e `fl:noteText`).

## 5. Para a sua leitura: escolhas que fiz e que são suas

O modelo veio do seu pedido. Os pontos abaixo são onde precisei escolher algo que o pedido não fixava; nenhum está escondido em axioma que você não tenha na seção 1.

1. **Disjunções do fluid body.** Afirmei `fluid body` disjunto de `portion of fluid` e de `MaterialArtifact`. Sem a primeira, os axiomas B2 e B4 não distinguiriam nada. **Não** afirmei disjunção com `object`, `fiat object part` e `object aggregate`: a nota de escopo diz que ele não é nenhum dos três, mas o OWL não proíbe. Se quiser a proibição, são três linhas.
2. **Um corpo, um sítio.** `contained in site` é funcional, e um sítio pode ter corpos sucessivos. Drenar e recarregar dá dois corpos, e por isso duas qualidades de pressão; a mesma série é sobre as duas. Segue de "existe enquanto o sítio contém fluido".
3. **Vazão.** O `flow rate` do copi-vocab (`COPI_0000054`) é `bfo:quality` e não pode ser característica de processo. Criei `COPI_0009104` com outro rótulo ("flow rate characteristic") e não toquei no vocab. Dois avisos: (a) o IOF Core define `ProcessCharacteristic` como resumo do processo inteiro (o exemplo dele é "average throughput") e deixa a variação no tempo para um "process profile" que ele não declara como classe; a série registra justamente a variação, e a nota de uso diz isso; (b) o processo é um `bfo:process` qualquer que ocorre no sítio; a nota indica `material flow` do core v2 como candidato, mas não o exigi, para a ponte não depender do core v2.
4. **Definições do copi-vocab que divergem da sua regra.** `level` está definido lá como "qualidade inerente a um vaso ou recipiente"; pela regra da ponte, nível observado é do corpo de fluido (B2), e o teste negativo mostra que nível afirmado no vaso fica inconsistente. `flow rate` está como qualidade de uma corrente. Não editei o vocab; fica para você decidir se as definições mudam.
5. **Escopo dos axiomas B.** Valem só para características sobre as quais alguma série é. A alternativa, restringir as classes do vocab de modo global (toda pressão é de corpo de fluido ou artefato), pareceu forte demais para uma ponte opcional.
6. **Composição e tempo.** "Parte do corpo no tempo da observação": o `has continuant part` do BFO 2020 em OWL lê-se "em algum tempo", e a ponte não registra quando a porção é parte do corpo. No exemplo, a porção é a amostra do analisador. Se a hora da amostra precisar entrar no modelo, falta um termo.
7. **A série se liga à especificação da posição de medição** (PT-101), não à da posição medida (V-101). As duas se encontram pela característica e seu portador. Foi como li "a especificação prescreve a medição".
8. **Rótulo do historiador** usa `iof:designates` direto, sem propriedade própria (no copi-floc, código e tag têm propriedades próprias).
9. **SOSA.** (a) O SOSA de 2017 não tem classe de coleção de observações; a série fica sem contraparte em SOSA e ganha a de IAO. (b) **Resolvido na seção 8**: a feição de interesse da vazão é o corpo de fluido que participa do escoamento. O texto original deste ponto era: Para a vazão, o portador é um processo, e você pediu "feição de interesse = o portador material". Não pus axioma que faça do processo uma feição de interesse; a consulta `t10-sosa-view.rq` devolve o processo nessa coluna, por ser o portador. Se a feição da vazão tiver de ser material, o candidato é o corpo de fluido da linha, e aí falta afirmar que ele participa do escoamento.
10. **Nota de manutenção.** Rótulo "maintenance note", com "maintenance notification" como alternativo; a definição cobre condição encontrada, pedido e trabalho feito (o ODP v0.8 a definia só como registro textual do trabalho). Confirme se é essa a extensão que você quer.
11. **Três propriedades de dados na manutenção, que você não pediu.** Sem data na atividade não há como ler o item dos períodos de instalação, e nem a IOF Maintenance nem o IOF Core declaram propriedade de dados. A data de criação do registro serve ao exemplo da ordem aberta antes da troca.
12. **"A atividade ocorre no sítio" não é axioma.** Restringir `MaintenanceActivity` seria mexer numa classe da IOF, e manutenção em oficina não ocorre em sítio de instalação. É padrão de uso, descrito na nota de `concerns position` e exercitado no teste.
13. **Item que recebeu a manutenção: sobreposição de intervalos.** A consulta devolve todo artefato cujo período de instalação se sobrepõe à atividade; na troca, saem a bomba que saiu e a que entrou.
14. **Anotações postas, pela ponte, em termos de fora dela**: `seeAlso` e `scopeNote` em `COPI_0009050`; `skos:closeMatch` em `iof:MeasurementProcess` e `iof:MeasurementInformationContentEntity` no arquivo de alinhamento. Só aparecem para quem carrega a ponte.

## 6. Verificado × inferido

**Verificado** (rodado ou lido na fonte):

- Os resultados da seção 4, na suíte rodada offline sobre o estado commitado.
- IOF Maintenance 202603, lida no arquivo baixado: as classes e propriedades que declara; que não tem termo de nota ou notificação; que não declara propriedade de dados; `MaintenanceProcess ⊑ PlannedProcess`, com algum `MaintainableMaterialItem` como participante e como entrada; `MaintenanceWorkOrderRecord ≡ ICE ⊓ describes some MaintenanceProcess ⊓ isInputOf some MaintenanceProcess`; `RequiredFunction ⊑ function ⊓ functionOf some MaintainableMaterialItem`; `MaintenanceState ⊑ MaterialState` (o relatório do rc.1 dava isso como não conferido; agora está).
- IOF Core 202603, no mirror: domínios e imagens de `isAbout`, `prescribedBy`, `describes`, `designates` (funcional), `processCharacteristicOf`; a definição e a nota de `ProcessCharacteristic`; que não há classe `ProcessProfile`.
- BFO 2020, no mirror: definições, domínios e imagens de `occurs in`, `located in`, `inheres in`, `bearer of`, `has continuant part`.
- A frase do BFO 2.0: conferida no PDF da referência (seção 1.2, "Object, Fiat Object Part and Object Aggregate are not intended to be an exhaustive list of every kind Material Entity", e, no tratamento de material entity, que não se deve associar axioma de fechamento às três).
- Brodaric, Hahmann e Gruninger, "Water features and their parts", Applied Ontology 14(1), 1–42, 2019: metadados conferidos no Crossref (DOI 10.3233/AO-190205).
- O3PO: título, autores, revista, volume e número do artigo conferidos no PDF local; o trecho em que os artefatos de informação são ligados por `is about` às propriedades das entidades da planta foi lido.
- SOSA: os sete termos usados existem em `http://www.w3.org/ns/sosa/` (baixado e lido); não há `ObservationCollection` nessa edição. IAO: os quatro IRIs e seus rótulos, no `iao.owl` baixado.
- As definições dos termos do ODP v0.8 mapeados no SSSOM, lidas em `ODP-FunctionalLocations/functional-location.ttl`.

**Inferido ou tomado do pedido, não conferido:**

- "Cadeia da O3PO" com os termos "rótulo do tag designa a série; a série é sobre a característica": o artigo usa `IAO:InformationEntity` e `IAO:isAbout` e fala de tags que apontam para sinais; a leitura em dois passos (rótulo, série) veio do seu pedido. Não abri o OWL da O3PO.
- O conteúdo do artigo de Brodaric et al.: só os metadados foram conferidos; que ele sustenta a distinção entre o corpo e a matéria que o constitui veio do pedido e do que conheço do artigo, sem leitura agora.
- Que a edição mais nova de SOSA/SSN tem classe de coleção de observações: não conferi.
- O comportamento de `make test-floc` dentro do contêiner ODK com as pontes (rodei o script direto, com o mesmo ROBOT e o catálogo).
- Que `make clean` preserva `vendor/iof-maintenance.rdf`: vale pelo que foi conferido para o outro arquivo de `vendor/` no rc.1; não repeti o teste no clone.

## 7. O que não foi feito

- As pontes não entraram em `copi-edit.owl`, `copi-odk.yaml`, nos alvos de publicação nem no deploy; `docs/copi-floc.html` não foi regenerado.
- O alocador do COPIeditor continua sem conhecer 9001–9099, 9101–9199 e 10000–19999 (item que já estava aberto; o `ID-RANGES.md` agora cita o bloco novo).
- Nada do tep3: a fase 2 fica para o seu próximo pedido.

## 8. Ajustes depois da sua leitura (2026-12-02)

*Três pontos desta seção foram revistos na seção 9: A7 saiu, a participação virou axioma, e as duas notas de `COPI_0009104` foram fundidas.*

Dois ajustes pedidos; as demais escolhas da seção 5 ficaram como estavam. O copi-vocab não foi editado. Nenhum termo COPI novo, nenhum ID novo.

**1. Vazão: a feição de interesse é o corpo de fluido que participa do escoamento.** A propriedade observada continua sendo a característica de vazão do processo (A3, sem mudança).

- Alinhamento (`copi-floc-observation-alignment.ttl`), dois axiomas novos:
  - A6: `fluid body ⊓ ∃has participant⁻.(∃processCharacteristicOf⁻.(flow rate characteristic ⊓ ∃series about⁻.⊤)) ⊑ sosa:FeatureOfInterest`.
  - A7: `sosa:FeatureOfInterest ⊑ bfo:material entity`.
- Exemplo (`t10-observation.ttl`): `flow-1 has participant body-line` (o corpo de fluido da linha L-104, que já existia no exemplo).
- Consulta (`t10-sosa-view.rq`): para a vazão, a coluna da feição de interesse devolve o corpo de fluido que participa do processo; antes devolvia o processo. Esperado: `flow-rate-1, body-line` nos dois instantes.
- `t10-sosa-site-not-feature.rq`: ganhou o ramo "processo classificado como feição de interesse" e `body-line` no controle.
- Verificações novas: o negativo do processo como feição de interesse (inconsistente por A7 e pela disjunção continuante/ocorrente do BFO) e a consulta `t10-foi-material.rq`.

**2. Nota de escopo na característica de vazão** (`COPI_0009104`, `skos:scopeNote`, en e pt-br): "Each observation is about the temporal part of the flow in the observed interval." / "Cada observação é sobre a parte temporal do escoamento no intervalo observado."

**Para a sua decisão:**

- **A7 é um axioma, não só uma consulta.** Li "verificação de que toda feição de interesse é material" como algo que o HermiT faça valer, no padrão de A1. Ele restringe `sosa:FeatureOfInterest` para quem carregar o alinhamento; o SOSA deixa a classe aberta. Se você queria só a consulta, basta remover A7; o negativo do processo deixaria então de ser inconsistente.
- **A participação do corpo de fluido no escoamento só está no exemplo.** Não pus axioma na ponte que obrigue todo processo com característica de vazão a ter um corpo de fluido como participante. Sem a asserção `has participant`, a vazão fica sem feição de interesse na leitura SOSA, e nenhuma verificação acusa.
- **A ponte sozinha não diz que porção de fluido é material.** Na primeira execução, `t10-foi-material.rq` rodava sobre a ponte com o alinhamento e apontou `portion-1` e `portion-2`: a ponte declara `portion of fluid` (`COPI_0000037`) sem importar o copi-vocab, e é o vocab que a põe sob `material entity`. A consulta exige que a feição seja material pelo que ela é, sem contar a classificação que A7 dá. Não acrescentei axioma: movi a verificação para a seção 12 da suíte, onde o vocab é carregado, e lá ela passa. Se a ponte tiver de garantir isso sozinha, falta `portion of fluid ⊑ material entity` na ponte ou a importação do vocab.
- **Nota de escopo e nota de uso.** A nota de uso de `COPI_0009104` continua dizendo que a característica sobre a qual a série é, é a vazão do processo tomado como um todo; a nota de escopo nova diz que cada observação é sobre a parte temporal. Leio as duas como compatíveis (série × observação), mas a parte temporal não é instanciada nem axiomatizada: fica só na nota.

**Verificado:** suíte inteira offline, 73 de 73; os dois resultados novos; a falha da primeira execução e a sua causa (a mesma consulta, rodada à mão sobre o grafo com o vocab, sem linhas). **Inferido:** que A7 como axioma é o que você quis por "verificação".

## 9. Segunda rodada de ajustes (2026-12-02)

Quatro ajustes pedidos. `copi-core.ttl` e copi-vocab intocados. Nenhum termo COPI novo, nenhum ID novo.

**1. A7 removido do alinhamento.** `sosa:FeatureOfInterest ⊑ bfo:material entity` deixou de ser axioma. "Toda feição de interesse é material" é só a consulta `t10-foi-material.rq`. O antigo negativo (`t10-neg-process-feature.ttl`) virou o arquivo de controle `t10-foi-not-material.ttl`: uma observação com o processo `flow-1` como feição de interesse é agora **consistente**, e a consulta devolve a linha esperada (`flow-1`, "feature of interest that is not a material entity"). O sítio como feição de interesse continua inconsistente (A1, sem mudança).

**2. Participante do escoamento, na ponte.** Axioma geral B6: `∃processCharacteristicOf⁻.(flow rate characteristic ⊓ ∃series about⁻.⊤) ⊑ ∃has participant.fluid body`. Consulta de mundo fechado `t10-flow-no-body.rq`, com o controle `t10-flow-no-body.ttl` (um segundo escoamento, `flow-2`, com vazão observada e sem participante afirmado: consistente pelo mundo aberto, e a consulta o aponta).

**3. `portion of fluid ⊑ bfo:material entity` repetido na ponte** (`COPI_0000037`, junto à declaração das classes do vocab, com comentário dizendo que repete o axioma do copi-vocab). A verificação de feição material voltou para a seção 10 da suíte e passa com a ponte e o alinhamento sozinhos, sem o vocab.

**4. Uma nota só em `COPI_0009104`.** A `iof-av:usageNote` e a `skos:scopeNote` viraram uma única `skos:scopeNote`: "The series is about the flow rate of the flow; each value of the series refers to the temporal part of the flow in the observed interval. IOF Core 202603 defines a process characteristic as a summary of an attribute over the whole process and leaves the variation in time to a 'process profile', which it does not declare as a class; the temporal part is therefore stated in this note only." (e a versão pt-br).

**Para a sua leitura:**

- Na nota fundida mantive a frase sobre o IOF Core (resumo do processo inteiro, "process profile" sem classe), que vinha da nota de uso, e acrescentei que a parte temporal fica só na nota. Se quiser só as duas orações do seu pedido, é cortar a segunda frase.
- Guardei a nota como `skos:scopeNote`; a classe ficou sem `iof-av:usageNote`.
- B6 fala de qualquer processo com característica de vazão observada; não exige que o corpo de fluido participante seja o do sítio em que o processo ocorre. No exemplo é (`body-line`, contido no sítio de L-104), mas nada o obriga.
- Sem A7, o ramo "processo classificado como feição de interesse" de `t10-sosa-site-not-feature.rq` continua lá; nos exemplos não devolve linha.

**Verificado:** suíte inteira offline, 77 de 77, sobre o estado commitado; os seis resultados novos (dois de consulta sem linhas, dois controles consistentes, dois controles com a linha esperada). **Inferido:** nada novo nesta rodada.
