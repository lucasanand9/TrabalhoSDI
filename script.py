import time
import random
import threading
from datetime import datetime
from cassandra.cluster import Cluster
from cassandra.query import SimpleStatement
from cassandra import ConsistencyLevel

# ==========================================
# CONFIGURAÇÕES DA SIMULAÇÃO
# ==========================================
TOTAL_CAMINHOES = 5000 # Quantidade exigida pela problemática
INTERVALO_SEGUNDOS = 10 # Frequência de envio em segundos
NUM_THREADS = 50 # "Dezenas de threads" dividindo o trabalho

# ==========================================
# CONEXÃO COM O CLUSTER CASSANDRA LOCAL
# ==========================================
print("Conectando ao cluster Cassandra...")
# Como as portas foram mapeadas no Docker para localhost, usamos 127.0.0.1

cluster = Cluster(['cassandra-node1', 'cassandra-node2', 'cassandra-node3'], port=9042)
session = cluster.connect('sistema_frota')

# 1. Cria o Keyspace (Banco de Dados) se não existir
session.execute("""
    CREATE KEYSPACE IF NOT EXISTS sistema_frota 
    WITH replication = {'class': 'SimpleStrategy', 'replication_factor': '3'}
""")

# 2. Conecta no Keyspace criado
session.set_keyspace('sistema_frota')

# 3. Cria a Tabela se não existir
session.execute("""
    CREATE TABLE IF NOT EXISTS historico_posicao (
        id_caminhao uuid,
        data_hora timestamp,
        latitude float,
        longitude float,
        PRIMARY KEY (id_caminhao, data_hora)
    )
""")

# Prepara a query de inserção para altíssima performance
# Configurar o Consistency Level (ex: ONE) será útil para os testes de Caos
insert_query = session.prepare("""
    INSERT INTO historico_posicao (id_caminhao, data_hora, latitude, longitude, velocidade, combustivel)
    VALUES (?, ?, ?, ?, ?, ?)
""")
insert_query.consistency_level = ConsistencyLevel.ONE

def simular_lote_caminhoes(id_inicio, id_fim, thread_id):
    """
    Função que cada thread vai rodar. Ela simula um grupo de caminhões
    atualizando suas posições a cada 10 segundos continuamente.
    """
    print(f"Thread-{thread_id} iniciada: Monitorando caminhões {id_inicio} até {id_fim}")
    
    while True:
        inicio_lote = time.time()
        
        # Percorre os caminhões designados para esta thread
        for i in range(id_inicio, id_fim + 1):
            id_cam = f"CAM-{i:04d}"
            
            # Geração de dados aleatórios
            agora = datetime.now()
            lat = random.uniform(-33.0, 5.0)      # Latitude genérica do Brasil
            lon = random.uniform(-73.0, -34.0)    # Longitude genérica do Brasil
            vel = random.randint(0, 110)          # Velocidade em km/h
            comb = random.randint(5, 100)         # Combustível em %
            
            # execute_async envia o dado sem bloquear a thread esperando a resposta do banco
            session.execute_async(insert_query, (id_cam, agora, lat, lon, vel, comb))
        
        # Calcula quanto tempo a thread levou para disparar todos e dorme o restante dos 10 segundos
        tempo_gasto = time.time() - inicio_lote
        tempo_espera = INTERVALO_SEGUNDOS - tempo_gasto
        
        if tempo_espera > 0:
            time.sleep(tempo_espera)

# INICIANDO AS THREADS
caminhoes_por_thread = TOTAL_CAMINHOES // NUM_THREADS
threads = []

print(f"Iniciando simulação com {NUM_THREADS} threads para {TOTAL_CAMINHOES} caminhões...")

for i in range(NUM_THREADS):
    id_inicio = (i * caminhoes_por_thread) + 1
    id_fim = (i + 1) * caminhoes_por_thread
    
    # Cria uma thread passando os IDs que ela vai gerenciar
    t = threading.Thread(target=simular_lote_caminhoes, args=(id_inicio, id_fim, i+1))
    t.daemon = True
    t.start()
    threads.append(t)

# Mantém o script principal rodando
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nSimulação encerrada pelo usuário.")
    cluster.shutdown()