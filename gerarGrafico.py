import pandas as pd
import matplotlib.pyplot as plt
from cassandra.cluster import Cluster
from cassandra.query import SimpleStatement
import sys

print("Conectando ao banco via DNS do Docker...")
cluster = Cluster(['cassandra-node1', 'cassandra-node2', 'cassandra-node3'])
session = cluster.connect('sistema_frota')
session.default_timeout = 120.0 

query = SimpleStatement("SELECT data_hora FROM historico_posicao", fetch_size=10000)
dados = [{'tempo': linha.data_hora} for linha in session.execute(query)]
df = pd.DataFrame(dados)

if df.empty:
    print("Nenhum dado encontrado no banco!")
    sys.exit(0)

print(f"Processando {len(df)} registros...")
df['tempo'] = pd.to_datetime(df['tempo'])
df.set_index('tempo', inplace=True)

# 1. Calcula o Throughput (Writes/sec)
insercoes_por_segundo = df.resample('s').size()
# 2. Calcula o Volume Acumulado
volume_acumulado = insercoes_por_segundo.cumsum()

# Lê os dados do Espião (Nós ativos)
try:
    df_nodos = pd.read_csv('/app/historico_nodos.csv')
    df_nodos['tempo'] = pd.to_datetime(df_nodos['tempo'])
    df_nodos.set_index('tempo', inplace=True)
except FileNotFoundError:
    print("ERRO: historico_nodos.csv não encontrado. Você rodou o monitor_nodos.py?")
    sys.exit(1)

# ==========================================
# GRÁFICO 1: THROUGHPUT (Escrita/Segundo)
# ==========================================
print("Desenhando Gráfico 1: Throughput...")
fig1, (ax1_1, ax1_2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)

ax1_1.plot(insercoes_por_segundo.index, insercoes_por_segundo.values, color='#006400', linewidth=2)
ax1_1.fill_between(insercoes_por_segundo.index, insercoes_por_segundo.values, color='#006400', alpha=0.2)
ax1_1.set_title("Taxa de Ingestão (Throughput) sob Estresse", fontsize=16, fontweight='bold')
ax1_1.set_ylabel("Writes / Segundo", fontsize=12)
ax1_1.grid(True, linestyle='--', alpha=0.7)

ax1_2.plot(df_nodos.index, df_nodos['ativos'], color='#8B0000', drawstyle='steps-post', linewidth=3)
ax1_2.fill_between(df_nodos.index, df_nodos['ativos'], color='#8B0000', alpha=0.2, step='post')
ax1_2.set_title("Disponibilidade do Cluster", fontsize=16, fontweight='bold')
ax1_2.set_xlabel("Horário da Execução", fontsize=12)
ax1_2.set_ylabel("Nós Ativos", fontsize=12)
ax1_2.set_yticks([0, 1, 2, 3])
ax1_2.grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()
fig1.savefig('/app/grafico_throughput_sdi.png', bbox_inches='tight', dpi=300)
plt.close(fig1)

# ==========================================
# GRÁFICO 2: VOLUME ACUMULADO
# ==========================================
print("Desenhando Gráfico 2: Volume Acumulado...")
fig2, (ax2_1, ax2_2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)

ax2_1.plot(volume_acumulado.index, volume_acumulado.values, color='#004b23', linewidth=3)
ax2_1.fill_between(volume_acumulado.index, volume_acumulado.values, color='#004b23', alpha=0.2)
ax2_1.set_title("Volume Total de Inserções (Acumulado)", fontsize=16, fontweight='bold')
ax2_1.set_ylabel("Total de Registros", fontsize=12)
ax2_1.grid(True, linestyle='--', alpha=0.7)

ax2_2.plot(df_nodos.index, df_nodos['ativos'], color='#8B0000', drawstyle='steps-post', linewidth=3)
ax2_2.fill_between(df_nodos.index, df_nodos['ativos'], color='#8B0000', alpha=0.2, step='post')
ax2_2.set_title("Disponibilidade do Cluster", fontsize=16, fontweight='bold')
ax2_2.set_xlabel("Horário da Execução", fontsize=12)
ax2_2.set_ylabel("Nós Ativos", fontsize=12)
ax2_2.set_yticks([0, 1, 2, 3])
ax2_2.grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()
fig2.savefig('/app/grafico_volume_sdi.png', bbox_inches='tight', dpi=300)
plt.close(fig2)

print("Sucesso! Imagens geradas:")
print("- grafico_throughput_sdi.png")
print("- grafico_volume_sdi.png")
cluster.shutdown()