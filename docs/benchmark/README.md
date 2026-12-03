# Benchmark de desempenho

Resultados de duas execuções locais informadas pelo autor em 29/11/2026,
antes e depois da otimização de consultas e índices do SQLite.

## Metodologia

- Windows 11, Python 3.14.3 e SQLite 3.50.4.
- Bancos temporários com dados fictícios: 1.000, 10.000, 50.000 e 100.000 transações, distribuídas entre 10 lojistas.
- 20 medições por operação após uma execução de aquecimento.
- Métricas: mediana, P95, média e máximo, em milissegundos.
- Sem servidor Flask/Socket.IO em execução, navegador, ngrok ou carga concorrente.
- Os CSVs originais são [antes_otimizacao.csv](antes_otimizacao.csv) e [depois_otimizacao.csv](depois_otimizacao.csv).

## Comparação — 100 mil transações

| Operação | Mediana antes (ms) | Mediana depois (ms) | P95 depois (ms) | Redução da mediana | Meta (ms) |
|---|---:|---:|---:|---:|---:|
| Página inicial admin | 19,43 | 4,32 | 5,37 | 77,78% | 100 |
| Última página admin | 773,58 | 12,06 | 12,82 | 98,44% | 100 |
| Página inicial lojista | 44,21 | 2,55 | 3,11 | 94,23% | 100 |
| Busca por pedido | 5576,03 | 298,69 | 333,21 | 94,64% | 300 |
| Filtro e ordenação | 64,63 | 65,81 | 67,23 | -1,82% | 200 |
| Estatísticas admin | 251,20 | 259,31 | 287,55 | -3,23% | 500 |
| Estatísticas lojista | 73,24 | 70,80 | 76,77 | 3,34% | 500 |
| Auditoria paginada | 17,04 | 16,37 | 16,86 | 3,91% | 100 |
| Exportação CSV lojista | 235,10 | 282,83 | 293,73 | -20,30% | 3000 |
| Análise e persistência | 55,91 | 45,05 | 47,95 | 19,43% | 100 |

## Interpretação

A busca por pedido teve redução de 94,6% na mediana; a paginação profunda,
98,4%. Todas as dez operações atenderam às metas sugeridas pela mediana.
Pelo P95, nove atenderam às metas: a busca atingiu 333,215 ms, acima da
meta de 300 ms. Algumas operações ficaram mais lentas (notadamente
exportação CSV); as diferenças não foram submetidas a análise estatística.
Os índices e as mudanças na paginação e normalização das buscas visaram
os gargalos identificados. Os 111 testes automatizados passaram na execução
local após a otimização (14,82 s, conforme resultado informado pelo autor).

Esses números não comprovam capacidade de atender 100 mil usuários,
latência ponta a ponta, escalabilidade concorrente ou eficácia antifraude.
Os CSVs contêm medições de operações, não registros de compradores.

## Reprodução

Na raiz do projeto, após instalar as dependências:

```powershell
python benchmark_desempenho.py
```

Para executar um cenário menor:

```powershell
python benchmark_desempenho.py --volumes 1000
```

O script utiliza bancos temporários e gera um CSV de resultados. Guarde
novas medições separadas dos CSVs históricos para preservar a comparação.
