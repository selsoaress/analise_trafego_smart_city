# 🚦 Análise de Tráfego Urbano (Smart City Jakarta)

Framework de análise exploratória e modelagem estatística para otimização de malha rodoviária urbana utilizando dados de sensores inteligentes.

## 📌 Escopo da Análise

* **Infraestrutura (`has_bus_lane`):** Impacto das faixas exclusivas de ônibus na velocidade média e fluidez das vias.
* **Qualidade Viária (`surface_condition`):** Como a degradação do asfalto afeta a velocidade real e reduz o volume máximo de pico suportado (vazão da via).
* **Efeito Cascata (Lag de 30 min):** Detecção de ondas de choque de tráfego usando a **Primeira Diferença (`.diff()`)** para isolar o ruído dia/noite e mapear a propagação real de engarrafamentos entre sensores vizinhos.

## 🛠️ Stack Técnica

* **Ambiente:** Marimo Notebook (reatividade estrita e isolamento de escopo).
* **Data Science:** `pandas`, `numpy`.
* **Visualização:** `matplotlib`, `seaborn` e `Streamlit` (Matrizes térmicas de lag, Boxplots e Histogramas de densidade).
