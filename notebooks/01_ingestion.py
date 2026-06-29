import marimo

__generated_with = "0.23.11"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import json
    import matplotlib.pyplot as plt

    return json, pd


@app.cell
def _(pd):
    dados_sensores = pd.read_csv("./data/bronze/traffic_sensor_data.csv")
    dados_trafego = pd.read_csv("./data/bronze/road_network.csv")

    dados_trafego
    return (dados_sensores,)


@app.cell
def _(dados_sensores):
    dados_sensores
    return


@app.cell
def _(json, pd):
    # 1. Carrega o arquivo JSON
    with open('./data/bronze/sensor_locations.json', 'r', encoding='utf-8') as f:
        dados_json = json.load(f)

    # 2. Extrai a lista de sensores e converte em DataFrame (removido o ['root'])
    df_sensores = pd.DataFrame(dados_json['sensors'])

    df_sensores.rename(columns={'road_segment_id': 'road_id'}, inplace=True)
    df_sensores['latitude'] = df_sensores['coordinates'].str['latitude']
    df_sensores['longitude'] = df_sensores['coordinates'].str['longitude']

    df_sensores = df_sensores[["latitude", "longitude", "sensor_id", "calibration_date", "district", "road_id", "location_name"]]

    df_sensores
    return (df_sensores,)


@app.cell
def _(df_sensores):
    # vamos agora salvar estes dados dos sensores em si

    df_sensores.to_csv("./data/silver/sensor_data.csv")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
