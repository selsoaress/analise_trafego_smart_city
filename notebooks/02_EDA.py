import marimo

__generated_with = "0.23.11"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    import numpy as np

    return mo, np, pd, plt, sns


@app.cell
def _(pd):
    dados_sensores_trafego = pd.read_csv("./data/bronze/traffic_sensor_data.csv")
    dados_rede = pd.read_csv("./data/bronze/road_network.csv")
    dados_sensores_dispositivos = pd.read_csv("./data/silver/sensor_data.csv")
    dados_sensores_trafego
    return dados_rede, dados_sensores_dispositivos, dados_sensores_trafego


@app.cell
def _(dados_rede):
    dados_rede
    return


@app.cell
def _(dados_sensores_dispositivos):
    dados_sensores_dispositivos
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 🚦 Perguntas de Negócio: Análise de Eficiência de Ruas e Gargalos Urbanos

    Este documento reúne perguntas estratégicas de negócio e a documentação das variáveis para guiar a análise de desempenho da malha rodoviária, o impacto da infraestrutura e a eficiência do fluxo de veículos.

    ---

    ## 📊 Dicionário de Dados (Colunas do Dataset)

    A tabela abaixo documenta as principais colunas extraídas dos arquivos `traffic_sensor_data.csv` e `road_network.csv`, identificando seu tipo e papel na análise de eficiência.

    | Nome da Coluna | Tipo de Dado | Origem | Descrição / Valores Comuns | Papel na Análise |
    | :--- | :--- | :--- | :--- | :--- |
    | `sensor_id` | Alfanumérico (ID) | Sensor | Identificador único do sensor de tráfego. | Chave de agrupamento espacial. |
    | `road_id` | Alfanumérico (ID) | Malha | Identificador único da rua/via. | Chave de cruzamento entre tabelas. |
    | `road_name` | Texto | Malha | Nome da rua ou avenida. | Identificação amigável nos relatórios. |
    | `timestamp` / `hourly` | Datetime / Inteiro | Sensor | Data e hora do registro do fluxo. | Dimensão temporal (identificar picos). |
    | `vehicle_count` | Inteiro | Sensor | Quantidade de veículos detectados no intervalo. | **Métrica de Volume (Demanda atual).** |
    | `average_speed` | Decimal (Float) | Sensor | Velocidade média real dos veículos (km/h). | **Métrica de Desempenho (Velocidade real).** |
    | `capacity_vehicles_per_hour` | Inteiro | Malha | Capacidade máxima teórica de veículos por hora. | **Métrica de Linha de Base (Capacidade).** |
    | `speed_limit` | Inteiro | Malha | Limite de velocidade legal da via (km/h). | **Métrica de Linha de Base (Velocidade ideal).** |
    | `road_type` | Categórico | Malha | Tipo da via (*Jalan Arteri*, *Kolektor*, *Lokal*). | Segmentação para comparação de eficiência. |
    | `has_bus_lane` | Booleano (0/1) | Malha | Indica se a via possui faixa exclusiva para ônibus. | Variável de impacto na infraestrutura. |
    | `has_bike_lanes` | Booleano (0/1) | Malha | Indica se a via possui ciclovia integrada. | Variável de impacto na infraestrutura. |
    | `surface_condition` | Categórico | Malha | Condição do asfalto (*Baik* [Bom], *Cukup* [Regular], *Rusak* [Ruim]). | Variável de impacto de qualidade física. |

    ---

    ## 📋 Perguntas de Negócio (Business Questions)

    ### 1. Diagnóstico de Capacidade e Saturação (Nível de Serviço - LOS)
    > *Essas perguntas ajudam a identificar onde a infraestrutura atual já não suporta a demanda de veículos.*

    * **Q1.1: Quais são as vias que operam acima de sua capacidade nominal?**
      * *Métrica:* Razão entre Volume Atual e Capacidade ($\frac{\text{vehicle\_count}}{\text{capacity\_vehicles\_per\_hour}}$). Quantas horas por dia o fluxo ultrapassa 100% da capacidade teórica?
    * **Q1.2: Qual é o "Nível de Serviço" (Level of Service) de cada tipo de rua em horários de pico?**
      * *Métrica:* Classificação do tráfego de A (fluxo livre) a F (congestionamento total) baseado na velocidade média real comparada ao limite de velocidade (`average_speed` / `speed_limit`).
    * **Q1.3: Quais sensores registram as maiores quedas de velocidade em relação ao limite permitido da via?**
      * *Métrica:* Desvio padrão e delta ($\Delta$) entre `speed_limit` e `average_speed` agrupado por `road_id`.

    ### 2. Impacto da Infraestrutura e Compartilhamento de Via
    > *Estas perguntas avaliam se intervenções urbanas modernas (como faixas exclusivas) prejudicam ou otimizam a eficiência geral.*

    * **Q2.1: A presença de faixas de ônibus (`has_bus_lane`) reduz a velocidade média dos carros nas vias arteriais?**
      * *Métrica:* Comparação da `average_speed` e `vehicle_count` de ruas do tipo *Jalan Arteri* que possuem faixa de ônibus versus as que não possuem.
    * **Q2.2: Como a qualidade do asfalto (`surface_condition`) afeta a eficiência do fluxo de veículos?**
      * *Métrica:* Comparação da velocidade média real (`average_speed`) em ruas classificadas como *Baik* (Boa), *Cukup* (Regular) e *Rusak* (Ruim). O asfalto ruim reduz o volume máximo suportado pela via?

    ### 3. Dinâmica Temporal e Gargalos Críticos
    > *Perguntas voltadas para entender o comportamento dinâmico do trânsito na cidade inteligente.*
    >
    * **Q3.1: Existe um efeito de "gargalo cascata"? (Ex: O trancamento da rua X causa o trancamento da rua Y trinta minutos depois?)**
      * *Métrica:* Análise de correlação temporal com *lag* (atraso) entre `sensor_id` vizinhos ou conectados na mesma rota.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Capacidade e Saturação

    **Q1.1: Quais são as vias que operam acima de sua capacidade nominal?**
    """)
    return


@app.cell
def _(dados_rede, dados_sensores_dispositivos, dados_sensores_trafego, pd):
    # vamos checar as vias para detectar superutilização. Começaremos realizando um merge entre as informações dos dispositivos em si e as suas respectivas medições.

    dados_sensores_base = pd.merge(dados_sensores_trafego, dados_sensores_dispositivos, on='sensor_id', how='left')
    rede_com_sensores = pd.merge(dados_rede, dados_sensores_base, on='road_id', how='left')

    # Agora realizando os calculos em si

    rede_com_sensores["saturation"] = rede_com_sensores["vehicle_count"] / rede_com_sensores["capacity_vehicles_per_hour"]
    rede_com_sensores
    return (rede_com_sensores,)


@app.cell
def _(plt, rede_com_sensores, sns):
    # Configurando o estilo do gráfico
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))

    # Plotando o histograma da coluna 'saturation'
    sns.histplot(
        data=rede_com_sensores, 
        x="saturation", 
        bins=30, 
        kde=True, 
        color="#2b5c8f"
    )

    # Adicionando uma linha vertical indicando o limite de capacidade (100%)
    plt.axvline(
        x=1.0, 
        color="red", 
        linestyle="--", 
        linewidth=2, 
        label="Capacidade Limite (100%)"
    )

    # Customizando títulos e legendas
    plt.title("Distribuição do Índice de Saturação das Vias", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Índice de Saturação (Volume / Capacidade)", fontsize=12)
    plt.ylabel("Frequência (Quantidade de Registros)", fontsize=12)
    plt.legend(fontsize=11)

    # Exibindo o gráfico
    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Felizmente, não há vias operando acima de sua capacidade nominal.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Q1.2: Qual é o "Nível de Serviço" (Level of Service) de cada tipo de rua em horários de pico?**
    """)
    return


@app.cell
def _(rede_com_sensores):
    # Como o nível de serviço é medido pela razão entre a velocidade média e o limite de velocidade (isto é, o quanto em média os usuários da pista estão utilizando o limite máximo de locomoção), podemos realizar uma visualização para constatar estes fatos:

    rede_com_sensores['speed_efficiency'] = rede_com_sensores['average_speed_kmh'] / rede_com_sensores['speed_limit_kmh']
    rede_com_sensores
    return


@app.cell
def _(plt, rede_com_sensores, sns):
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))

    # Plotando o histograma
    sns.histplot(
        data=rede_com_sensores, 
        x="speed_efficiency", 
        bins=30, 
        kde=True, 
        color="#2ca02c"
    )

    # Adicionando faixas de referência visuais para o Nível de Serviço (LOS)
    # Uma linha em 0.3 (Trânsito muito lento / Crítico) e outra em 0.8 (Fluxo bom)
    plt.axvline(x=0.3, color="darkred", linestyle=":", linewidth=2, label="Crítico (Abaixo de 30% da velocidade permitida)")
    plt.axvline(x=0.8, color="darkgreen", linestyle=":", linewidth=2, label="Fluido (Acima de 80% da velocidade permitida)")

    # Customizando títulos e legendas
    plt.title("Distribuição da Eficiência de Velocidade (Nível de Serviço)", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Razão de Velocidade (Velocidade Média Real / Limite da Via)", fontsize=12)
    plt.ylabel("Frequência (Quantidade de Registros)", fontsize=12)
    plt.legend(fontsize=10, loc="upper left")

    # Ajustando limites do gráfico já que a razão raramente passa muito de 1.2
    plt.xlim(0, 4)

    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Perceba que há vias em que as pessoas chegam a 4x o limite de velocidade! Observando com cuidado os dados, podemos atestar que as vias estão sendo excedidas (são vias projetadas para limites de 20 km/h, possivelmente residenciais, em que motoristas estão chegando a 80 km/h). Pode ser necessário a fiscalização e construção de infraestrutura para que ao se utilizar estas vias como atalhos não ocorram acidentes. Uma visualização mais cuidadosa será fornecida na análise geoespacial.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Q1.3: Quais sensores registram as maiores quedas de velocidade em relação ao limite permitido da via?**
    """)
    return


@app.cell
def _(rede_com_sensores):
    # Vamos calcular o desvio padrão das velocidades sobre as mesmas vias de modo a identificar vias com menor previsibilidade de fluxo de tráfego

    desvio_por_rua = rede_com_sensores.groupby("road_name")["average_speed_kmh"].std().sort_values(ascending=False)
    desvio_por_rua
    return


@app.cell
def _(plt, rede_com_sensores, sns):
    # 1. Garanta que a coluna delta esteja criada no seu DataFrame
    rede_com_sensores["speed_delta"] = rede_com_sensores["speed_limit_kmh"] - rede_com_sensores["average_speed_kmh"]

    # 2. Configurando o gráfico
    plt.figure(figsize=(10, 6))

    sns.histplot(
        data=rede_com_sensores, 
        x="speed_delta", 
        bins=30, 
        kde=True, 
        color="#e377c2"
    )

    # Linha de referência no zero
    plt.axvline(
        x=0, 
        color="black", 
        linestyle="-", 
        linewidth=1.5, 
        label="No Limite da Via (Delta = 0)"
    )

    # Customizando o gráfico
    plt.title("Histograma do Delta de Velocidade", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Delta (Limite de Velocidade - Velocidade Média Real)", fontsize=12)
    plt.ylabel("Frequência de Registros", fontsize=12)
    plt.legend(fontsize=10)

    # Inverte o eixo X se quiser que o lado direito represente "mais rápido", 
    # mas mantendo o padrão matemático: valores negativos = velocidade real maior que o limite.
    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Note que os desvios-padrão são todos muito altos. Isto possivelmente se dá pois as vias com sensores são as mais movimentadas e, eventualmente, há congestionamentos que travam completamente a via. Sob fluxo livre, elas se tornam vias de velocidade. Este efeito pêndulo de grandes metrópoles (como é o caso de Jacarta, dona do dataset) pode ser observado com o delta de velocidades no histograma acima.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Impacto de Infraestrutura e Compartilhamento de Via
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Q2.1: A presença de faixas de ônibus (`has_bus_lane`) reduz a velocidade média dos carros nas vias arteriais?**
    """)
    return


@app.cell
def _(rede_com_sensores):
    # definindo datasets temporários

    vias_sem_onibus = rede_com_sensores[rede_com_sensores['has_bus_lane'] == False]
    vias_com_onibus = rede_com_sensores[rede_com_sensores['has_bus_lane'] == True]
    return


@app.cell
def _(plt, rede_com_sensores, sns):
    # Configurando o ambiente de plots com 2 subplots lado a lado
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Corrigindo a paleta para aceitar variações de tipos (Booleanos, Strings ou Inteiros)
    paleta_corrigida = {True: "#1f77b4", False: "#ff7f0e", "1": "#1f77b4", "0": "#ff7f0e", 1: "#1f77b4", 0: "#ff7f0e"}

    # --- GRÁFICO 1: Histograma Sobreposto ---
    sns.histplot(
        data=rede_com_sensores,
        x="average_speed_kmh", # mude para average_speed_kmh se necessário
        hue="has_bus_lane",
        kde=True,
        element="step",
        stat="density",
        common_norm=False,
        palette=paleta_corrigida,
        ax=axes[0]
    )
    axes[0].set_title("Distribuição de Velocidade Média: Com vs Sem Faixa de Ônibus", fontsize=12, fontweight='bold')
    axes[0].set_xlabel("Velocidade Média (km/h)")
    axes[0].set_ylabel("Densidade")

    # --- GRÁFICO 2: Boxplot ---
    sns.boxplot(
        data=rede_com_sensores,
        x="has_bus_lane",
        y="average_speed_kmh", # mude para average_speed_kmh se necessário
        palette=paleta_corrigida,
        ax=axes[1]
    )
    axes[1].set_title("Comparação Estatística de Velocidade por Tipo de Via", fontsize=12, fontweight='bold')
    axes[1].set_xlabel("Possui Faixa de Ônibus? (has_bus_lane)")
    axes[1].set_ylabel("Velocidade Média (km/h)")
    axes[1].set_xticklabels(["Sem Faixa", "Com Faixa"])

    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    As distribuições são bem semelhantes, estatisticamente indistinguíveis na prática.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Q2.2: Como a qualidade do asfalto (`surface_condition`) afeta a eficiência do fluxo de veículos?**
    """)
    return


@app.cell
def _(plt, rede_com_sensores, sns):
    # 1. Criar um dicionário de tradução para as condições do asfalto
    traducao_asfalto = {
        "Baik": "Boa",
        "Cukup": "Regular",
        "Rusak": "Ruim"
    }

    # Criar uma nova coluna com os nomes em português para o relatório
    rede_com_sensores["condicao_asfalto"] = rede_com_sensores["surface_condition"].map(traducao_asfalto)

    # ==============================================================================
    # ANÁLISE 1: Impacto na Velocidade Média Real
    # ==============================================================================
    analise_velocidade = rede_com_sensores.groupby("condicao_asfalto")["average_speed_kmh"].agg(["mean", "std", "count"]).reindex(["Boa", "Regular", "Ruim"])

    print("--- IMPACTO DA QUALIDADE DO ASFALTO NA VELOCIDADE MÉDIA ---")
    print(analise_velocidade.rename(columns={"mean": "Velocidade Média (km/h)", "std": "Desvio Padrão", "count": "Total Registros"}))


    # ==============================================================================
    # ANÁLISE 2: O asfalto ruim reduz o volume máximo suportado (Vazão)?
    # ==============================================================================
    # Primeiro, descobrimos o volume máximo que cada rua individual conseguiu registrar
    pico_por_rua = rede_com_sensores.groupby(["road_id", "condicao_asfalto"])["vehicle_count"].max().reset_index()

    # Agora, tiramos a média desses picos agrupados pela condição do asfalto
    analise_volume_max = pico_por_rua.groupby("condicao_asfalto")["vehicle_count"].mean().reindex(["Boa", "Regular", "Ruim"])

    print("\n--- CAPACIDADE MÁXIMA REAL SUPORTADA (Média dos Picos de Volume) ---")
    print(analise_volume_max.to_frame().rename(columns={"vehicle_count": "Média de Veículos no Pico/Hora"}))


    # ==============================================================================
    # VISUALIZAÇÃO GRÁFICA (Variáveis renomeadas para evitar conflito no Marimo)
    # ==============================================================================
    sns.set_theme(style="whitegrid")
    fig_asfalto, axes_asfalto = plt.subplots(1, 2, figsize=(16, 6))

    # Gráfico da Esquerda: Boxplot de Velocidade
    sns.boxplot(
        data=rede_com_sensores,
        x="condicao_asfalto",
        y="average_speed_kmh",
        order=["Boa", "Regular", "Ruim"],
        palette="Blues_r",
        ax=axes_asfalto[0]
    )
    axes_asfalto[0].set_title("Velocidade Média por Condição do Asfalto", fontsize=12, fontweight='bold')
    axes_asfalto[0].set_xlabel("Qualidade do Asfalto")
    axes_asfalto[0].set_ylabel("Velocidade Média Real (km/h)")

    # Gráfico da Direita: Barras de Volume Máximo no Pico
    sns.barplot(
        data=pico_por_rua,
        x="condicao_asfalto",
        y="vehicle_count",
        order=["Boa", "Regular", "Ruim"],
        palette="Oranges_r",
        errorbar=None,
        ax=axes_asfalto[1]
    )
    axes_asfalto[1].set_title("Volume Máximo de Pico Suportado por Tipo de Asfalto", fontsize=12, fontweight='bold')
    axes_asfalto[1].set_xlabel("Qualidade do Asfalto")
    axes_asfalto[1].set_ylabel("Média do Volume Máximo Gravado (Veículos/Hora)")

    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Observe que não foram constatados sensores em ruas com qualidade de asfalto ruim. Isto se dá pois os programas de cidades inteligentes usualmente instalam sensores apenas em ruas próprias para receber o upgrade de infraestrutura com radares.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Q3.1: Existe um efeito de "gargalo cascata"? (Ex: O trancamento da rua X causa o trancamento da rua Y trinta minutos depois?)**
    """)
    return


@app.cell
def _(pd, rede_com_sensores):
    # 1. Garantir que o timestamp está no formato correto de data/hora
    rede_com_sensores['timestamp'] = pd.to_datetime(rede_com_sensores['timestamp'])

    # 2. Criar uma Pivot Table: Linhas = Tempo, Colunas = Sensores, Valores = Velocidade Média
    # Vamos usar a velocidade porque quando o trânsito trava em um, a velocidade cai.
    df_temporal = rede_com_sensores.pivot_table(
        index='timestamp', 
        columns='sensor_id', 
        values='average_speed_kmh'
    ).sort_index()

    df_temporal
    return (df_temporal,)


@app.cell
def _(df_temporal, plt):
    # seria legal deixar isso aqui dinamico no relatorio final pra ver como o trafego se comporta em uma rua em relação a outra e mostrar no mapa onde essas ruas estão pra fazer sentido dos dados

    todos_os_sensores = df_temporal.columns.tolist()
    sensor_X = todos_os_sensores[0]  # Substitua pelo ID real do sensor "causador"
    sensor_Y = todos_os_sensores[1]  # Substitua pelo ID real do sensor "afetado"

    # Vamos assumir que seus dados coletam de 5 em 5 minutos. 
    # 30 minutos de atraso significariam 6 linhas de deslocamento (6 * 5 min = 30 min)
    # Ajuste o 'periods' de acordo com o intervalo do seu dataset!
    passos_atraso = 6  

    # Criando as versões com atraso (Lag)
    velocidade_sensor_X = df_temporal[sensor_X]
    velocidade_sensor_Y_futuro = df_temporal[sensor_Y].shift(-passos_atraso) # Y visto 30 min depois

    # 4. Calcular a correlação
    correlacao_cascata = velocidade_sensor_X.corr(velocidade_sensor_Y_futuro)

    print(f"--- ANÁLISE DE GARGALO CASCATA (Lag de 30 min) ---")
    print(f"Sensor Origem (X): {sensor_X}")
    print(f"Sensor Destino (Y): {sensor_Y}")
    print(f"Correlação Temporal: {correlacao_cascata:.2f}")

    # ==============================================================================
    # VISUALIZAÇÃO DO EFEITO CASCATA
    # ==============================================================================
    fig_gargalo, ax_gargalo = plt.subplots(figsize=(12, 5))

    # Plotando uma amostra de um dia específico para ficar legível visualmente
    # (Pegando as primeiras 48 linhas como exemplo de um período do dia)
    amostra_grafico = df_temporal.head(48)

    ax_gargalo.plot(amostra_grafico.index, amostra_grafico[sensor_X], label=f"Rua X ({sensor_X}) - Agora", color='#1f77b4', linewidth=2)
    ax_gargalo.plot(amostra_grafico.index, amostra_grafico[sensor_Y].shift(-passos_atraso), label=f"Rua Y ({sensor_Y}) - 30 min depois", color='#d62728', linestyle='--', linewidth=2)

    ax_gargalo.set_title("Efeito Gargalo Cascata: Onda de Choque do Tráfego", fontsize=12, fontweight='bold')
    ax_gargalo.set_xlabel("Horário do Registro")
    ax_gargalo.set_ylabel("Velocidade Média (km/h)")
    ax_gargalo.legend()

    plt.tight_layout()
    # plt.show()
    return


@app.cell
def _(np, pd, plt, rede_com_sensores, sns):
    # Isso aqui pode ser mostrado como um mapa de calor sobre as ruas em si, mostrando o que acontece ao longo do dia via seleção do usuário em 30 minutos seguintes no timestamp do dataset

    # 1. Garantir que o timestamp está no formato correto de data e hora
    rede_com_sensores['timestamp'] = pd.to_datetime(rede_com_sensores['timestamp'])

    # 2. Criar a Pivot Table de VOLUME (vehicle_count) para capturar o aumento de tráfego
    df_volume_temporal = rede_com_sensores.pivot_table(
        index='timestamp', 
        columns='sensor_id', 
        values='average_speed_kmh'
    ).sort_index()

    # Preencher eventuais lacunas de tempo estruturais por amostragem temporal
    df_volume_temporal = df_volume_temporal.interpolate(method='time').ffill().bfill()

    # 3. Configurar o atraso (Lag) - 6 períodos equivalem a 30 minutos (se intervalo for de 5 min)
    passos_atraso_definitivo = 3 

    # Criamos a tabela deslocada onde o "futuro" dos sensores (Y) é alinhado ao presente
    df_futuro = df_volume_temporal.shift(-passos_atraso_definitivo)

    # 4. Calcular a matriz de correlação de Lag de forma robusta via Pandas
    # Correlaciona cada coluna do presente com cada coluna do futuro
    matriz_cascata = pd.DataFrame(
        index=df_volume_temporal.columns,
        columns=df_volume_temporal.columns
    )

    for col_x in df_volume_temporal.columns:
        # Correlação do sensor X no presente com TODOS os sensores no futuro
        matriz_cascata.loc[col_x] = df_futuro.corrwith(df_volume_temporal[col_x])

    # Garantir que os dados internos sejam numéricos para o Seaborn não falhar
    matriz_cascata = matriz_cascata.astype(float)

    # ==============================================================================
    # 5. GERAR O NOVO DATAFRAME DE PARES (Abordagem NumPy estável contra reexecuções)
    # ==============================================================================
    ids_sensores = df_volume_temporal.columns.values
    grid_X, grid_Y = np.meshgrid(ids_sensores, ids_sensores, indexing='ij')

    df_conexoes_cascata = pd.DataFrame({
        'sensor_origem_X': grid_X.flatten(),
        'sensor_destino_Y_futuro': grid_Y.flatten(),
        'correlacao_cascata': matriz_cascata.values.flatten()
    })

    # Filtrar para remover o sensor correlacionando com ele mesmo e ordenar pelos maiores impactos
    df_conexoes_cascata = df_conexoes_cascata[
        df_conexoes_cascata['sensor_origem_X'] != df_conexoes_cascata['sensor_destino_Y_futuro']
    ].sort_values(by='correlacao_cascata', ascending=False).reset_index(drop=True)

    # Exibe o topo das maiores propagações de tráfego encontradas
    print("--- TOP 10 GARGALOS EM CASCATA DETECTADOS (30 MIN DE LAG) ---")
    print(df_conexoes_cascata.head(10))

    # ==============================================================================
    # 6. EXIBIR A MATRIZ DE CORRELAÇÃO DE CORRIDA (HEATMAP COM ESCALA CORRIGIDA)
    # ==============================================================================
    sns.set_theme(style="white")
    fig_matriz, ax_matriz = plt.subplots(figsize=(12, 10))

    # Selecionar top 15 sensores mais movimentados para o gráfico ficar legível
    sensores_principais = rede_com_sensores.groupby('sensor_id')['vehicle_count'].mean().nlargest(15).index
    matriz_reduzida = matriz_cascata.loc[sensores_principais, sensores_principais]

    # Fixamos vmin e vmax para abrir o espectro de cores de 0 a 1 completo
    sns.heatmap(
        matriz_reduzida, 
        annot=True, 
        fmt=".2f", 
        cmap="YlOrRd", 
        vmin=0.0, 
        vmax=1.0, 
        linewidths=.5, 
        ax=ax_matriz
    )

    ax_matriz.set_title("Matriz de Efeito Cascata: Volume Agora (Linhas) vs Volume +30min (Colunas)", fontsize=14, fontweight='bold', pad=15)
    ax_matriz.set_xlabel("Sensor Destino (Impactado 30 min depois)")
    ax_matriz.set_ylabel("Sensor Origem (Gargalo Inicial)")

    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Observe que o tráfego é bem uniforme. As ruas em melhor condição mudam muito. Precisamos de visualizações mais interessantes, como a alteração no volume de tráfego desde a última vez que o radar foi verificado ao longo do dia para ver o efeito de "cidade viva".
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
