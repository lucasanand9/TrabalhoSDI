import time
import pandas as pd
from datetime import datetime
from cassandra.cluster import Cluster
import sys

print("Iniciando o espião do Cluster via Docker DNS...")
try:
    # Conecta utilizando o nome dos containers na rede
    cluster = Cluster(['cassandra-node1', 'cassandra-node2', 'cassandra-node3'])
    session = cluster.connect()
except Exception as e:
    print(f"Erro ao conectar: {e}")
    sys.exit(1)

dados_status = []
print("Monitorando a saúde dos nós... (O CSV está sendo atualizado em tempo real)")

while True:
    try:
        # Conta quantos nós estão UP
        nodos_ativos = sum(1 for host in cluster.metadata.all_hosts() if host.is_up)
        agora = datetime.now()
        
        dados_status.append({'tempo': agora, 'ativos': nodos_ativos})
        print(f"[{agora.strftime('%H:%M:%S')}] Nós ativos: {nodos_ativos}/3")
        
        # Salva o arquivo a cada iteração na pasta /app (que estará mapeada para o seu Windows)
        pd.DataFrame(dados_status).to_csv("/app/historico_nodos.csv", index=False)
        
        time.sleep(1)
    except KeyboardInterrupt:
        break
    except Exception as e:
        print(f"Aviso durante o monitoramento: {e}")
        time.sleep(1)

cluster.shutdown()