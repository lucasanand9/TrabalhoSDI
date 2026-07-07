# Simulador de Frota IoT - Apache Cassandra

Projeto prático desenvolvido para a disciplina de Sistemas Distribuídos (UDESC).

## 👥 Equipe
* Lucas Anand Mazotti Ferretti
* Giovanna Cabral De Souza Guedes
* Ana Beatriz Eckert

## 📌 Arquitetura
O projeto utiliza **Docker** para orquestrar um cluster do Apache Cassandra com 3 nós e um simulador em Python que injeta dados assíncronos simulando uma frota de caminhões. A infraestrutura demonstra na prática conceitos de escalabilidade horizontal, tolerância a falhas e consistência eventual.

## 🚀 Guia de Execução e Teste de Caos

Este passo a passo demonstra como rodar a infraestrutura, monitorar a inserção de dados e realizar testes de tolerância a falhas derrubando nós do cluster em tempo real.

### 1. Iniciar os contêineres
Suba toda a infraestrutura com o comando abaixo:
```bash
docker compose up -d --build
```

### 2. Verificar a ingestão de dados
Deixe rodando por cerca de 1 minuto para acumular um bom volume inicial. Depois, acesse o nó 1 para mostrar que os dados estão entrando:
```bash
docker exec -it cassandra-node1 cqlsh
```
No terminal do banco de dados, execute:
```sql
USE sistema_frota;
SELECT * FROM historico_posicao LIMIT 20;

-- Execute o COUNT duas vezes com um intervalo de tempo para provar que o banco está enchendo:
SELECT COUNT(*) FROM historico_posicao;   
SELECT COUNT(*) FROM historico_posicao;   
exit
```

### 3. Teste de Falha: Derrubar Nó 1
Derrube o primeiro servidor para testar a resiliência:
```bash
docker compose stop cassandra-node1
```
*(Aguarde aproximadamente 1 minuto para o tráfego ser redirecionado e processado).*

Entre no nó 2 para provar que ele tem os dados e continua operando:
```bash
docker exec -it cassandra-node2 cqlsh
```
```sql
USE sistema_frota;
SELECT * FROM historico_posicao LIMIT 20;
exit
```

### 4. Teste de Falha Crítico: Derrubar Nó 2
Derrube mais um servidor (restando apenas 1 nó no cluster inteiro):
```bash
docker compose stop cassandra-node2
```
*(Aguarde aproximadamente 1 minuto).*

Entre no nó 3 para mostrar que os dados continuam seguros e fluindo:
```bash
docker exec -it cassandra-node3 cqlsh
```
```sql
USE sistema_frota;
SELECT * FROM historico_posicao LIMIT 20;
exit
```

### 5. Recuperação do Cluster
Religue os nós que caíram para demonstrar o recurso de *Hinted Handoff* (recuperação e sincronização automática):
```bash
docker compose start cassandra-node1 cassandra-node2
```
*(Aguarde mais 1 minuto para a rede se estabilizar e os dados atrasados serem sincronizados).*

### 6. Encerrar Simulação
Desligue o envio de dados e o monitor de contagem:
```bash
docker compose stop simulador-frota monitor-nodos
```

### 7. Geração dos Gráficos de Resultados
Para comprovar a alta disponibilidade, rode o script analítico dentro de um contêiner efêmero na mesma rede. Isso irá ler o banco e plotar os gráficos de volume e taxa de ingestão:
```bash
docker run --rm -v "C:\Users\Lucas\Documents\TrabalhoSDI:/app" -w /app --network trabalhosdi_cassandra-net python:3.12-slim bash -c "pip install --no-cache-dir cassandra-driver pandas matplotlib && python gerarGrafico.py"
```
